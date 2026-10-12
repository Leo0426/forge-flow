#!/usr/bin/env python3
"""Read-only verification, including POSIX PTY regressions. Allows a dirty tree."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    if os.name != 'posix' or shutil.which('bash') is None:
        print('verification requires POSIX PTYs and bash', file=sys.stderr)
        return 1
    commands = [
        [sys.executable, str(ROOT / 'tools/check_skills.py')],
        ['bash', '-n', str(ROOT / 'skills/engineering/wizard/template.sh')],
        [sys.executable, '-m', 'unittest', 'discover', '-s', str(ROOT / 'tools'), '-p', 'test_*.py'],
    ]
    for command in commands:
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode:
            print(f'verification failed: {command}', file=sys.stderr)
            return 1
    print('verification OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
