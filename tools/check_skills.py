#!/usr/bin/env python3
"""Check ForgeFlow source registration and committed Codex distribution sync."""

from __future__ import annotations

import sys
from pathlib import Path

from plugin_entries import check_plugin_entries

from release import (
    check_codex_skill_package,
    check_registrations,
    check_third_party_notices,
    check_versions,
    skill_dirs_on_disk,
)


def main() -> None:
    errors: list[str] = []
    check_plugin_entries(Path(__file__).resolve().parent.parent, errors)
    if not errors:
        check_registrations(errors)
        check_versions(errors)
        check_third_party_notices(errors)
        check_codex_skill_package(errors)
    if errors:
        for error in errors:
            print(f"  ✗ {error}", file=sys.stderr)
        sys.exit("skill checks failed")

    print(f"skill checks OK ({len(skill_dirs_on_disk())} skills)")


if __name__ == "__main__":
    main()
