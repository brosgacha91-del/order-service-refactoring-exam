import os
import subprocess
from pathlib import Path

HOOK_CONTENT = """#!/bin/sh
set -eu

python -m ruff check .
python -m ruff format --check .
python -m pytest -q
"""


def main() -> None:
    root = Path(
        subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    )
    hooks_path = Path(
        subprocess.run(
            ["git", "rev-parse", "--git-path", "hooks"],
            check=True,
            capture_output=True,
            text=True,
            cwd=root,
        ).stdout.strip()
    )
    if not hooks_path.is_absolute():
        hooks_path = root / hooks_path
    hook_path = hooks_path / "pre-commit"
    if hook_path.exists():
        raise SystemExit(
            f"Hook already exists; inspect it before replacing: {hook_path}"
        )

    hooks_path.mkdir(parents=True, exist_ok=True)
    with hook_path.open("x", encoding="utf-8", newline="\n") as hook:
        hook.write(HOOK_CONTENT)
    if os.name != "nt":
        hook_path.chmod(0o755)
    print(f"Installed quality gate: {hook_path}")


if __name__ == "__main__":
    main()
