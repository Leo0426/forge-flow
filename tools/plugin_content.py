"""Shared source-to-Codex content transformations."""

from __future__ import annotations

import re

CODEX_UNSUPPORTED_FRONTMATTER = (
    "disable-model-invocation",
    "command",
    "argument-hint",
)


def remove_frontmatter_field(text: str, field: str) -> str:
    """Remove one top-level scalar from YAML frontmatter, leaving body examples intact."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text

    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            break
        if re.match(rf"^{re.escape(field)}:\s*", line):
            del lines[index]
            break
    return "".join(lines)


def normalize_markdown(text: str) -> str:
    """Match the deterministic Markdown normalization used in distributions."""
    return "\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n"


def codex_markdown(text: str, *, is_skill_file: bool = False) -> str:
    if is_skill_file:
        for field in CODEX_UNSUPPORTED_FRONTMATTER:
            text = remove_frontmatter_field(text, field)
    return normalize_markdown(text)
