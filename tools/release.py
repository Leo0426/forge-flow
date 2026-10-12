#!/usr/bin/env python3
"""
Release ForgeFlow: preflight checks, version bump, changelog, build, commit, tag.

Usage:
  python3 tools/release.py patch            # 0.1.0 -> 0.1.1
  python3 tools/release.py minor            # 0.1.0 -> 0.2.0
  python3 tools/release.py major            # 0.1.0 -> 1.0.0
  python3 tools/release.py 1.2.3            # explicit version
  python3 tools/release.py patch --dry-run  # checks + plan only, no writes
  python3 tools/release.py patch --push     # also push commit and tag to origin

Steps:
  1. preflight  - clean working tree; skill registrations and cross-harness
                  invocation metadata are consistent
  2. bump       - update version in .claude-plugin/plugin.json and marketplace.json
  3. changelog  - archive Unreleased; fall back to commits since last tag
  4. build      - generate Claude packages and the committed Codex distribution
  5. commit+tag - commit manifests, Codex package and changelog; create tag
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

from plugin_content import codex_markdown

ROOT = Path(__file__).parent.parent
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_JSON = ROOT / ".claude-plugin" / "marketplace.json"
CHANGELOG = ROOT / "CHANGELOG.md"
CODEX_MARKETPLACE_JSON = ROOT / ".agents" / "plugins" / "marketplace.json"
CODEX_PLUGIN_DIR = ROOT / "plugins" / "forgeflow"


def run(cmd: list[str], check: bool = True) -> str:
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if check and result.returncode != 0:
        sys.exit(f"error: {' '.join(cmd)}\n{result.stderr.strip()}")
    return result.stdout.strip()


def fail(errors: list[str]) -> None:
    for e in errors:
        print(f"  ✗ {e}", file=sys.stderr)
    sys.exit("preflight failed")


# ---------- preflight ----------

def check_clean_tree(errors: list[str]) -> None:
    if run(["git", "status", "--porcelain"]):
        errors.append("working tree not clean — commit or stash first")


def skill_dirs_on_disk() -> set[str]:
    found = set()
    for skill_md in (ROOT / "skills").glob("*/*/SKILL.md"):
        found.add(f"{skill_md.parent.parent.name}/{skill_md.parent.name}")
    return found


def markdown_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "\n".join(lines[1:index])
    return ""


def nested_yaml_raw_value(text: str, section: str, key: str) -> str | None:
    """Read one raw scalar from the repository's small indentation-based YAML."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.strip() != f"{section}:" or line != line.lstrip():
            continue

        block: list[tuple[int, str]] = []
        for nested in lines[index + 1 :]:
            if nested and nested == nested.lstrip():
                break
            if not nested.strip() or nested.lstrip().startswith("#"):
                continue
            indent = len(nested) - len(nested.lstrip(" "))
            block.append((indent, nested.lstrip(" ")))

        if not block:
            return None
        direct_indent = min(indent for indent, _ in block)
        for indent, nested in block:
            if indent != direct_indent:
                continue
            match = re.match(rf"^{re.escape(key)}:\s*(.*?)\s*$", nested)
            if match:
                return match.group(1).split(" #", 1)[0].strip() or None
        return None
    return None


def nested_yaml_value(text: str, section: str, key: str) -> str | None:
    raw = nested_yaml_raw_value(text, section, key)
    return raw.strip("'\"") if raw else None


def check_registrations(errors: list[str]) -> None:
    disk = skill_dirs_on_disk()

    names = [rel.split("/")[1] for rel in disk]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        errors.append(
            "duplicate skill names cannot be flattened for Codex: "
            + ", ".join(duplicates)
        )

    config = json.loads(PLUGIN_JSON.read_text())
    configured = config["skills"]
    if len(configured) != len(set(configured)):
        errors.append("plugin.json contains duplicate skill paths")
    plug = {p.removeprefix("./skills/") for p in configured}

    readme = (ROOT / "README.md").read_text()
    top = set(re.findall(r"\[`([a-z-]+/[a-z-]+)`\]\(skills/", readme))
    explicit_invocations = set(
        re.findall(r"(?:/|\$)forgeflow:([a-z-]+)", readme)
    )

    buckets = set()
    for bucket_readme in (ROOT / "skills").glob("*/README.md"):
        body = bucket_readme.read_text()
        for name in re.findall(r"\[`([a-z-]+)/`\]", body):
            buckets.add(f"{bucket_readme.parent.name}/{name}")

    for label, entries in [
        ("plugin.json", plug),
        ("top README", top),
        ("bucket README", buckets),
    ]:
        for missing in sorted(disk - entries):
            errors.append(f"{missing} missing from {label}")
        for stale in sorted(entries - disk):
            errors.append(f"{stale} in {label} but not on disk")

    for name in sorted(d.split("/")[1] for d in disk):
        if name not in explicit_invocations:
            errors.append(f"{name} missing from README explicit invocation list")
    for stale in sorted(explicit_invocations - set(names)):
        errors.append(f"{stale} in README explicit invocation list but not on disk")

    # every SKILL.md frontmatter name must match its directory
    for rel in sorted(disk):
        skill_dir = ROOT / "skills" / rel
        skill_text = (skill_dir / "SKILL.md").read_text()
        frontmatter = markdown_frontmatter(skill_text)
        m = re.search(r"^name:\s*(\S+)", frontmatter, re.MULTILINE)
        if not m:
            errors.append(f"{rel}/SKILL.md has no frontmatter name")
        elif m.group(1) != rel.split("/")[1]:
            errors.append(f"{rel}/SKILL.md frontmatter name '{m.group(1)}' != directory name")

        description = re.search(
            r"^description:\s*(.*)$", frontmatter, re.MULTILINE
        )
        if not description:
            errors.append(f"{rel}/SKILL.md has no frontmatter description")
        else:
            value = description.group(1).strip().strip("'\"")
            if value in {">", "|", ">-", "|-"}:
                tail = frontmatter[description.end() :]
                if not re.search(r"^\s+\S", tail, re.MULTILINE):
                    errors.append(f"{rel}/SKILL.md has an empty folded description")
            elif not value:
                errors.append(f"{rel}/SKILL.md has an empty description")

        metadata_path = skill_dir / "agents" / "openai.yaml"
        if not metadata_path.is_file():
            errors.append(f"{rel} missing agents/openai.yaml")
            continue

        metadata = metadata_path.read_text()
        for field in ("display_name", "short_description"):
            raw_value = nested_yaml_raw_value(metadata, "interface", field)
            value = nested_yaml_value(metadata, "interface", field)
            if not value:
                errors.append(f"{rel}/agents/openai.yaml missing interface.{field}")
            elif not (
                len(raw_value or "") >= 2
                and raw_value[0] in "'\""
                and raw_value[-1] == raw_value[0]
            ):
                errors.append(
                    f"{rel}/agents/openai.yaml interface.{field} must be quoted"
                )
            elif field == "short_description" and not 25 <= len(value) <= 64:
                errors.append(
                    f"{rel}/agents/openai.yaml interface.short_description "
                    f"must be 25-64 characters (got {len(value)})"
                )

        claude_user_invoked = bool(
            re.search(
                r"^disable-model-invocation:\s*true\s*$",
                frontmatter,
                re.MULTILINE,
            )
        )
        codex_user_invoked = (
            nested_yaml_value(metadata, "policy", "allow_implicit_invocation")
            == "false"
        )
        if claude_user_invoked != codex_user_invoked:
            errors.append(
                f"{rel} user-invocation policy mismatch: "
                "disable-model-invocation:true must exactly match "
                "policy.allow_implicit_invocation:false"
            )


def check_versions(errors: list[str]) -> None:
    manifests = {
        ".claude-plugin/plugin.json": PLUGIN_JSON,
        ".claude-plugin/marketplace.json": MARKETPLACE_JSON,
        "plugins/forgeflow/.codex-plugin/plugin.json": (
            CODEX_PLUGIN_DIR / ".codex-plugin" / "plugin.json"
        ),
    }
    versions: dict[str, str | None] = {}
    for label, path in manifests.items():
        if not path.is_file():
            errors.append(f"versioned manifest missing: {label}")
            continue
        versions[label] = json.loads(path.read_text()).get("version")

    present = {version for version in versions.values() if version}
    if len(present) > 1:
        detail = ", ".join(
            f"{label}={version or 'missing'}" for label, version in versions.items()
        )
        errors.append(f"manifest versions do not match: {detail}")
    for label, version in versions.items():
        if not version:
            errors.append(f"{label} has no version")


def check_third_party_notices(errors: list[str]) -> None:
    source = ROOT / "THIRD_PARTY_NOTICES.md"
    packaged = CODEX_PLUGIN_DIR / "THIRD_PARTY_NOTICES.md"
    if not source.is_file():
        errors.append(
            "THIRD_PARTY_NOTICES.md is required for adapted third-party material"
        )
        return
    if not packaged.is_file():
        errors.append("plugins/forgeflow/THIRD_PARTY_NOTICES.md is missing")
    elif packaged.read_bytes() != source.read_bytes():
        errors.append("Codex Plugin THIRD_PARTY_NOTICES.md is stale")

    source_license = ROOT / "LICENSE"
    packaged_license = CODEX_PLUGIN_DIR / "LICENSE"
    if not source_license.is_file():
        errors.append("LICENSE is required in every ForgeFlow distribution")
    elif not packaged_license.is_file():
        errors.append("plugins/forgeflow/LICENSE is missing")
    elif packaged_license.read_bytes() != source_license.read_bytes():
        errors.append("Codex Plugin LICENSE is stale")


def check_codex_skill_package(errors: list[str]) -> None:
    """Ensure committed Codex skills exactly match transformed canonical sources."""
    config = json.loads(PLUGIN_JSON.read_text())
    expected_dirs = {
        Path(skill_path).name: ROOT / skill_path.removeprefix("./")
        for skill_path in config["skills"]
    }
    packaged_root = CODEX_PLUGIN_DIR / "skills"
    if not packaged_root.is_dir():
        errors.append("plugins/forgeflow/skills is missing")
        return

    actual_dirs = {path.name for path in packaged_root.iterdir() if path.is_dir()}
    expected_names = set(expected_dirs)
    for name in sorted(expected_names - actual_dirs):
        errors.append(f"Codex Plugin skill missing: {name}")
    for name in sorted(actual_dirs - expected_names):
        errors.append(f"Codex Plugin has stale skill: {name}")

    for name in sorted(expected_names & actual_dirs):
        source_dir = expected_dirs[name]
        packaged_dir = packaged_root / name
        source_files = {
            path.relative_to(source_dir)
            for path in source_dir.rglob("*")
            if path.is_file()
        }
        packaged_files = {
            path.relative_to(packaged_dir)
            for path in packaged_dir.rglob("*")
            if path.is_file()
        }
        if source_files != packaged_files:
            missing = ", ".join(
                str(path) for path in sorted(source_files - packaged_files)
            )
            extra = ", ".join(
                str(path) for path in sorted(packaged_files - source_files)
            )
            detail = "; ".join(
                part
                for part in (
                    f"missing [{missing}]" if missing else "",
                    f"extra [{extra}]" if extra else "",
                )
                if part
            )
            errors.append(f"Codex Plugin files differ for {name}: {detail}")

        for relative in sorted(source_files & packaged_files):
            source_path = source_dir / relative
            packaged_path = packaged_dir / relative
            if source_path.suffix == ".md":
                expected = codex_markdown(
                    source_path.read_text(),
                    is_skill_file=relative == Path("SKILL.md"),
                ).encode()
            else:
                expected = source_path.read_bytes()
            if packaged_path.read_bytes() != expected:
                errors.append(f"Codex Plugin content is stale: {name}/{relative}")

        packaged_skill = packaged_dir / "SKILL.md"
        if packaged_skill.is_file():
            frontmatter = markdown_frontmatter(packaged_skill.read_text())
            keys = set(re.findall(r"^([A-Za-z0-9_-]+):", frontmatter, re.MULTILINE))
            allowed = {"name", "description", "license", "allowed-tools", "metadata"}
            unsupported = sorted(keys - allowed)
            if unsupported:
                errors.append(
                    f"Codex Plugin {name}/SKILL.md has unsupported frontmatter: "
                    + ", ".join(unsupported)
                )


# ---------- version ----------

def next_version(current: str, bump: str) -> str:
    if re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", bump):
        if tuple(map(int, bump.split("."))) <= tuple(map(int, current.split("."))):
            sys.exit(f"error: target version {bump} must be greater than {current}")
        return bump
    major, minor, patch = (int(x) for x in current.split("."))
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    sys.exit(f"error: bump must be major/minor/patch or X.Y.Z, got '{bump}'")


def check_target_tag(version: str, errors: list[str]) -> None:
    result = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", f"refs/tags/v{version}"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if result.returncode == 0:
        errors.append(f"target tag v{version} already exists")
    elif result.returncode != 1:
        errors.append(f"cannot check target tag v{version}: {result.stderr.strip()}")


def write_version(version: str) -> None:
    for path in (PLUGIN_JSON, MARKETPLACE_JSON):
        data = json.loads(path.read_text())
        data["version"] = version
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


# ---------- changelog ----------

def commits_since_last_tag() -> tuple[str | None, list[str]]:
    last_tag = run(["git", "describe", "--tags", "--abbrev=0"], check=False) or None
    rev_range = f"{last_tag}..HEAD" if last_tag else "HEAD"
    log = run(["git", "log", rev_range, "--format=%s", "--no-merges"], check=False)
    subjects = [s for s in log.splitlines() if s and not s.startswith("chore(release)")]
    return last_tag, subjects


def prepend_changelog(version: str, subjects: list[str]) -> None:
    today = datetime.date.today().isoformat()
    body = CHANGELOG.read_text() if CHANGELOG.exists() else "# Changelog\n"
    # Only a level-two Unreleased section is consumed; nested headings survive.
    unreleased = re.search(r"^## Unreleased[ \t]*$", body, re.MULTILINE)
    notes = ""
    if unreleased:
        following = re.search(r"^## ", body[unreleased.end():], re.MULTILINE)
        end = unreleased.end() + following.start() if following else len(body)
        notes = body[unreleased.end():end].strip()
        body = body[:unreleased.start()] + body[end:]
    if not notes:
        notes = "\n".join(f"- {s}" for s in subjects) or "- （无记录的变更）"
    section = f"## v{version} — {today}\n\n{notes}\n"
    head, sep, rest = body.partition("\n## ")
    new = head.rstrip() + "\n\n" + section + ("\n## " + rest if sep else "")
    CHANGELOG.write_text(new)


# ---------- main ----------

def main() -> None:
    parser = argparse.ArgumentParser(description="Release ForgeFlow")
    parser.add_argument("bump", help="major | minor | patch | X.Y.Z")
    parser.add_argument("--dry-run", action="store_true", help="checks and plan only")
    parser.add_argument("--push", action="store_true", help="push commit and tag to origin")
    args = parser.parse_args()

    errors: list[str] = []
    check_clean_tree(errors)
    if errors:
        fail(errors)
    verification = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "verify.py")], cwd=ROOT
    )
    if verification.returncode != 0:
        fail(["verification failed — no release files changed"])
    current = json.loads(PLUGIN_JSON.read_text())["version"]
    version = next_version(current, args.bump)
    check_target_tag(version, errors)
    if errors:
        fail(errors)
    print("preflight OK")
    last_tag, subjects = commits_since_last_tag()

    print(f"version   : {current} -> {version}")
    print(f"changelog : archive nonempty Unreleased, otherwise {len(subjects)} commits since {last_tag or 'repo start'}")

    if args.dry_run:
        for s in subjects:
            print(f"  - {s}")
        print("dry run — nothing written")
        return

    write_version(version)
    prepend_changelog(version, subjects)

    build = subprocess.run([sys.executable, str(ROOT / "tools" / "build_plugins.py")], cwd=ROOT)
    if build.returncode != 0:
        sys.exit("error: build failed — version files changed but not committed")

    run(
        [
            "git",
            "add",
            str(PLUGIN_JSON),
            str(MARKETPLACE_JSON),
            str(CODEX_MARKETPLACE_JSON),
            str(CODEX_PLUGIN_DIR),
            str(CHANGELOG),
        ]
    )
    run(["git", "commit", "-m", f"chore(release): v{version}"])
    run(["git", "tag", "-a", f"v{version}", "-m", f"ForgeFlow v{version}"])
    print(f"released v{version} (commit + tag created)")

    if args.push:
        run(["git", "push", "origin", "HEAD", "--follow-tags"])
        print("pushed to origin")
    else:
        print("push with: git push origin HEAD --follow-tags")


if __name__ == "__main__":
    main()
