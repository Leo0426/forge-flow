"""Validate ForgeFlow's local discovery contracts, without network or installation."""
from __future__ import annotations

import json
from pathlib import Path


def read_object(path: Path, errors: list[str]) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        errors.append(f"cannot read plugin entry {path}: {error}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"plugin entry must be an object: {path}")
        return {}
    return data


def check_plugin_entries(root: Path, errors: list[str], *, source_root: Path | None = None,
                         codex_only: bool = False, marketplace_name: str = "forgeflow") -> None:
    """Check published entry files; source_root permits checking a staged build."""
    root = root.resolve()
    source_root = (source_root or root).resolve()
    package = root / 'plugins/forgeflow'
    codex = read_object(package / '.codex-plugin/plugin.json', errors)
    if codex.get('name') != 'forgeflow':
        errors.append('Codex plugin name must be forgeflow')
    if codex.get('skills') != './skills/' or not (package / 'skills').is_dir():
        errors.append('Codex plugin skills entry must resolve to ./skills/')

    market = read_object(root / '.agents/plugins/marketplace.json', errors)
    if market.get('name') != marketplace_name:
        errors.append(f'Codex marketplace name must be {marketplace_name}')
    entries = market.get('plugins')
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        errors.append('Codex marketplace must contain exactly one plugin entry')
    else:
        entry = entries[0]
        if entry.get('name') != 'forgeflow' or entry.get('source') != {'source': 'local', 'path': './plugins/forgeflow'}:
            errors.append('Codex marketplace must reference forgeflow at ./plugins/forgeflow')
        if not (package / '.codex-plugin/plugin.json').is_file():
            errors.append('Codex marketplace source has no plugin manifest')

    if codex_only:
        return
    claude = read_object(root / '.claude-plugin/plugin.json', errors)
    if claude.get('name') != 'forgeflow':
        errors.append('Claude plugin name must be forgeflow')
    skills = claude.get('skills')
    if not isinstance(skills, list) or not skills:
        errors.append('Claude skills must be a nonempty list')
    else:
        for relative in skills:
            if not isinstance(relative, str):
                errors.append('Claude skill paths must be strings')
                continue
            target = (source_root / relative).resolve()
            if not target.is_relative_to(source_root / 'skills') or not (target / 'SKILL.md').is_file():
                errors.append(f'Claude skill entry does not resolve inside skills/: {relative}')

    market = read_object(root / '.claude-plugin/marketplace.json', errors)
    if market.get('name') != 'forgeflow':
        errors.append('Claude marketplace name must be forgeflow')
    entries = market.get('plugins')
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        errors.append('Claude marketplace must contain exactly one plugin entry')
    else:
        entry = entries[0]
        source = entry.get('source')
        if entry.get('name') != 'forgeflow' or not isinstance(source, dict) or source.get('source') != 'github':
            errors.append('Claude marketplace must reference the forgeflow GitHub plugin')
        else:
            repo = source.get('repo')
            if not isinstance(repo, str) or len(repo.split('/')) != 2 or not all(repo.split('/')) or codex.get('repository') != f'https://github.com/{repo}':
                errors.append('Claude GitHub source must match the Codex repository')
