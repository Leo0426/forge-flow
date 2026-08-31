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
from pathlib import Path

from plugin_content import codex_markdown

ROOT = Path(__file__).parent.parent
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
    dirs = []
    missing = []
    for skill_path in config["skills"]:
        resolved = (ROOT / skill_path).resolve()
        if not resolved.is_dir():
            missing.append(resolved)
            continue
        dirs.append(resolved)
    if missing:
        formatted = "\n".join(f"  - {path}" for path in missing)
        sys.exit(f"error: configured skill directories not found:\n{formatted}")
    return dirs


def build_claude_code(config: dict, skill_dirs: list[Path]) -> Path:
    out = BUILD_DIR / "claude-code" / "forgeflow"
    if out.exists():
        shutil.rmtree(out)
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
    if plugin_dir.exists():
        shutil.rmtree(plugin_dir)
    plugin_dir.mkdir(parents=True)

    skill_names = [skill_dir.name for skill_dir in skill_dirs]
    duplicates = sorted({name for name in skill_names if skill_names.count(name) > 1})
    if duplicates:
        sys.exit(f"error: duplicate skill names cannot be flattened: {', '.join(duplicates)}")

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


def build_codex(config: dict, skill_dirs: list[Path]) -> tuple[Path, Path]:
    """Build the committed online package and an isolated local marketplace."""
    build_codex_plugin(config, skill_dirs, CODEX_PLUGIN_DIR)
    write_codex_marketplace(CODEX_MARKETPLACE_JSON, "forgeflow", "ForgeFlow")

    marketplace_root = BUILD_DIR / "codex"
    local_plugin_dir = marketplace_root / "plugins" / "forgeflow"
    if marketplace_root.exists():
        shutil.rmtree(marketplace_root)
    local_plugin_dir.parent.mkdir(parents=True)
    shutil.copytree(CODEX_PLUGIN_DIR, local_plugin_dir)
    write_codex_marketplace(
        marketplace_root / ".agents" / "plugins" / "marketplace.json",
        "forgeflow-local",
        "ForgeFlow Local",
    )

    return marketplace_root, CODEX_PLUGIN_DIR


def main():
    config = load_plugin_config()
    skill_dirs = resolve_skill_dirs(config)

    if not skill_dirs:
        print("error: no valid skill directories found", file=sys.stderr)
        sys.exit(1)

    cc_out = build_claude_code(config, skill_dirs)
    codex_marketplace, codex_plugin = build_codex(config, skill_dirs)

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
