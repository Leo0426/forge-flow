#!/usr/bin/env python3
"""
Build Claude Code and Codex plugin packages from .claude-plugin/plugin.json.

Output:
  build/plugins/claude-code/forgeflow/   - load with: claude --plugin-dir
  plugins/forgeflow/                     - published Codex plugin package
  .agents/plugins/marketplace.json       - Git/repo Codex marketplace
  build/plugins/codex/                   - local Codex development marketplace
    .agents/plugins/marketplace.json
    plugins/forgeflow/
      .codex-plugin/plugin.json
      skills/
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

from plugin_content import codex_markdown
from plugin_entries import check_plugin_entries

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
BUILD_DIR = ROOT / "build" / "plugins"
CODEX_PLUGIN_DIR = ROOT / "plugins" / "forgeflow"
CODEX_MARKETPLACE_JSON = ROOT / ".agents" / "plugins" / "marketplace.json"
THIRD_PARTY_NOTICES = ROOT / "THIRD_PARTY_NOTICES.md"
LICENSE_FILE = ROOT / "LICENSE"


def load_plugin_config() -> dict:
    if not THIRD_PARTY_NOTICES.is_file():
        sys.exit(
            "error: THIRD_PARTY_NOTICES.md is required because ForgeFlow "
            "contains adapted third-party material"
        )
    if not LICENSE_FILE.is_file():
        sys.exit("error: LICENSE is required in every ForgeFlow distribution")
    with open(PLUGIN_JSON) as f:
        return json.load(f)


def resolve_skill_dirs(config: dict) -> list[Path]:
    paths = config.get("skills")
    if not isinstance(paths, list) or not paths:
        sys.exit("error: skills must be a nonempty list")
    dirs = []
    names = set()
    for skill_path in paths:
        if not isinstance(skill_path, str):
            sys.exit("error: skill paths must be strings")
        resolved = (ROOT / skill_path).resolve()
        if not resolved.is_relative_to(ROOT / "skills"):
            sys.exit(f"error: skill path outside skills/: {skill_path}")
        if len(resolved.relative_to(ROOT / "skills").parts) != 2:
            sys.exit(f"error: expected skills/<bucket>/<name>: {skill_path}")
        if resolved.name in names:
            sys.exit(f"error: duplicate skill names cannot be flattened: {resolved.name}")
        names.add(resolved.name)
        for required in ("SKILL.md", "agents/openai.yaml"):
            if not (resolved / required).is_file():
                sys.exit(f"error: required skill file missing: {skill_path}/{required}")
        dirs.append(resolved)
    return dirs


def build_claude_code(config: dict, skill_dirs: list[Path], out: Path) -> Path:
    out.mkdir(parents=True)

    # Copy each skill directory, preserving bucket/skill structure relative to skills/
    for skill_dir in skill_dirs:
        rel = skill_dir.relative_to(ROOT / "skills")
        dest = out / "skills" / rel
        shutil.copytree(skill_dir, dest)

    # Write plugin manifest with updated skill paths
    manifest = {k: v for k, v in config.items() if k != "skills"}
    manifest["skills"] = [
        f"./skills/{skill_dir.relative_to(ROOT / 'skills')}"
        for skill_dir in skill_dirs
    ]
    plugin_dir = out / ".claude-plugin"
    plugin_dir.mkdir()
    with open(plugin_dir / "plugin.json", "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    shutil.copy2(THIRD_PARTY_NOTICES, out / THIRD_PARTY_NOTICES.name)
    shutil.copy2(LICENSE_FILE, out / LICENSE_FILE.name)

    return out


def build_codex_plugin(config: dict, skill_dirs: list[Path], plugin_dir: Path) -> None:
    """Build a self-contained Codex plugin with one skill per direct child."""
    plugin_dir.mkdir(parents=True)

    for skill_dir in skill_dirs:
        dest = plugin_dir / "skills" / skill_dir.name
        shutil.copytree(skill_dir, dest)
        skill_md = dest / "SKILL.md"
        for markdown_file in dest.rglob("*.md"):
            markdown_file.write_text(
                codex_markdown(
                    markdown_file.read_text(),
                    is_skill_file=markdown_file == skill_md,
                )
            )

    # Plugin manifest: .codex-plugin/plugin.json
    plugin_manifest = {
        "name": config["name"],
        "version": config["version"],
        "description": config["description"],
        "author": config.get("author", {}),
        "homepage": "https://github.com/Leo0426/forge-flow",
        "repository": "https://github.com/Leo0426/forge-flow",
        "license": config.get("license", "MIT"),
        "keywords": [
            "software-engineering",
            "agent-workflow",
            "tdd",
            "architecture",
            "code-review",
        ],
        "skills": "./skills/",
        "interface": {
            "displayName": "ForgeFlow",
            "shortDescription": config["description"],
            "longDescription": (
                "覆盖问题发现、决策、实现、评审、发布和运维的 AI 协作软件工程工作流。"
            ),
            "developerName": config.get("author", {}).get("name", ""),
            "category": "Engineering",
            "capabilities": ["Interactive"],
            "websiteURL": "https://github.com/Leo0426/forge-flow",
            "defaultPrompt": [
                "判断当前任务最适合使用哪个 ForgeFlow skill。",
                "使用 ForgeFlow 将这个需求拆成可验证的工程任务。",
                "使用 ForgeFlow 审查当前代码变更。",
            ],
        },
    }
    codex_plugin_dir = plugin_dir / ".codex-plugin"
    codex_plugin_dir.mkdir()
    with open(codex_plugin_dir / "plugin.json", "w") as f:
        json.dump(plugin_manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    shutil.copy2(THIRD_PARTY_NOTICES, plugin_dir / THIRD_PARTY_NOTICES.name)
    shutil.copy2(LICENSE_FILE, plugin_dir / LICENSE_FILE.name)


def write_codex_marketplace(path: Path, name: str, display_name: str) -> None:
    marketplace_manifest = {
        "name": name,
        "interface": {"displayName": display_name},
        "plugins": [
            {
                "name": "forgeflow",
                "source": {"source": "local", "path": "./plugins/forgeflow"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Engineering",
            }
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(marketplace_manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")


def build_codex(config: dict, skill_dirs: list[Path], staging: Path) -> tuple[Path, Path]:
    """Build the committed online package and an isolated local marketplace."""
    package = staging / "plugins" / "forgeflow"
    build_codex_plugin(config, skill_dirs, package)
    write_codex_marketplace(staging / ".agents/plugins/marketplace.json", "forgeflow", "ForgeFlow")

    marketplace_root = staging / "build/plugins/codex"
    local_plugin_dir = marketplace_root / "plugins" / "forgeflow"
    local_plugin_dir.parent.mkdir(parents=True)
    shutil.copytree(package, local_plugin_dir)
    write_codex_marketplace(
        marketplace_root / ".agents" / "plugins" / "marketplace.json",
        "forgeflow-local",
        "ForgeFlow Local",
    )

    return marketplace_root, package


def publish_outputs(outputs: list[tuple[Path, Path]], backup_root: Path) -> None:
    """Swap completed outputs; restore earlier outputs on a normal rename failure."""
    for _, destination in outputs:
        if destination.is_symlink():
            raise ValueError(f"output must not be a symlink: {destination}")
    backup_root.mkdir()
    moved = []
    try:
        for index, (staged, destination) in enumerate(outputs):
            destination.parent.mkdir(parents=True, exist_ok=True)
            backup = backup_root / str(index)
            if destination.exists():
                destination.rename(backup)
            moved.append((staged, destination, backup))
            staged.rename(destination)
    except (OSError, ValueError):
        for staged, destination, backup in reversed(moved):
            if not staged.exists() and destination.exists():
                destination.rename(staged)
            if backup.exists():
                backup.rename(destination)
        raise


def main():
    config = load_plugin_config()
    skill_dirs = resolve_skill_dirs(config)

    cc_out = BUILD_DIR / "claude-code" / "forgeflow"
    codex_marketplace, codex_plugin = BUILD_DIR / "codex", CODEX_PLUGIN_DIR
    staging = Path(tempfile.mkdtemp(prefix=".forgeflow-build-", dir=ROOT))
    published = False
    try:
        staged_claude = build_claude_code(config, skill_dirs, staging / "build/plugins/claude-code/forgeflow")
        staged_market, staged_plugin = build_codex(config, skill_dirs, staging)
        # Validate discovery paths in the complete staged bundle before replacing outputs.
        staged_config = staging / ".claude-plugin"
        staged_config.mkdir()
        shutil.copy2(PLUGIN_JSON, staged_config / "plugin.json")
        shutil.copy2(ROOT / ".claude-plugin/marketplace.json", staged_config / "marketplace.json")
        errors = []
        check_plugin_entries(staging, errors, source_root=ROOT)
        check_plugin_entries(staged_market, errors, codex_only=True, marketplace_name="forgeflow-local")
        staged_manifest = json.loads((staged_claude / ".claude-plugin/plugin.json").read_text())
        if staged_manifest != config:
            errors.append("generated Claude manifest differs from source")
        if errors:
            sys.exit("error: generated plugin entries invalid: " + "; ".join(errors))
        publish_outputs([
            (staged_claude, cc_out), (staged_market, codex_marketplace),
            (staged_plugin, codex_plugin),
            (staging / ".agents/plugins/marketplace.json", CODEX_MARKETPLACE_JSON),
        ], staging / "backups")
        published = True
    finally:
        backup = staging / "backups"
        if not published and backup.exists() and any(backup.iterdir()):
            print(f"build recovery files retained at: {staging}", file=sys.stderr)
        else:
            shutil.rmtree(staging)

    print(f"built {len(skill_dirs)} skills")
    print(f"  claude-code : {cc_out.relative_to(ROOT)}")
    print(f"  codex online: {codex_plugin.relative_to(ROOT)}")
    print(f"  codex local : {codex_marketplace.relative_to(ROOT)}")
    print()
    print("load claude-code plugin:")
    print(f"  claude --plugin-dir ./{cc_out.relative_to(ROOT)}")
    print()
    print("load codex plugin locally:")
    print(f"  codex plugin marketplace add ./{codex_marketplace.relative_to(ROOT)}")
    print("  codex plugin add forgeflow@forgeflow-local")


if __name__ == "__main__":
    main()
