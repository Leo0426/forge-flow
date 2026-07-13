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
  1. preflight  - clean working tree; skill registrations consistent across
                  plugin.json, top README, bucket READMEs and slash list
  2. bump       - update version in .claude-plugin/plugin.json and marketplace.json
  3. changelog  - prepend a section to CHANGELOG.md from commits since last tag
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


def check_registrations(errors: list[str]) -> None:
    disk = skill_dirs_on_disk()

    config = json.loads(PLUGIN_JSON.read_text())
    plug = {p.removeprefix("./skills/") for p in config["skills"]}

    readme = (ROOT / "README.md").read_text()
    top = set(re.findall(r"\[`([a-z-]+/[a-z-]+)`\]\(skills/", readme))
    slash = set(re.findall(r"/forgeflow:([a-z-]+)", readme))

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
        if name not in slash:
            errors.append(f"{name} missing from README slash-command list")

    # every SKILL.md frontmatter name must match its directory
    for rel in sorted(disk):
        text = (ROOT / "skills" / rel / "SKILL.md").read_text()
        m = re.search(r"^name:\s*(\S+)", text, re.MULTILINE)
        if not m:
            errors.append(f"{rel}/SKILL.md has no frontmatter name")
        elif m.group(1) != rel.split("/")[1]:
            errors.append(f"{rel}/SKILL.md frontmatter name '{m.group(1)}' != directory name")


# ---------- version ----------

def next_version(current: str, bump: str) -> str:
    if re.fullmatch(r"\d+\.\d+\.\d+", bump):
        return bump
    major, minor, patch = (int(x) for x in current.split("."))
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    sys.exit(f"error: bump must be major/minor/patch or X.Y.Z, got '{bump}'")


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
    lines = [f"## v{version} — {today}", ""]
    lines += [f"- {s}" for s in subjects] or ["- （无记录的变更）"]
    section = "\n".join(lines) + "\n"

    if CHANGELOG.exists():
        body = CHANGELOG.read_text()
        # insert after the "# Changelog" heading, before the first version section
        head, sep, rest = body.partition("\n## ")
        new = head.rstrip() + "\n\n" + section + ("\n## " + rest if sep else "")
    else:
        new = "# Changelog\n\n" + section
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
    check_registrations(errors)
    if errors:
        fail(errors)
    print("preflight OK")

    current = json.loads(PLUGIN_JSON.read_text())["version"]
    version = next_version(current, args.bump)
    last_tag, subjects = commits_since_last_tag()

    print(f"version   : {current} -> {version}")
    print(f"changelog : {len(subjects)} commits since {last_tag or 'repo start'}")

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
