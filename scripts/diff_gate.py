"""Fail if UAT-locked files differ from the repository root (UAT baseline) commit."""
from __future__ import annotations

import subprocess
import sys

LOCKED = [
    "app/baseline_forecast.py",
    "app/data_ingestion.py",
    "app/shared_utils.py",
]


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def main() -> int:
    try:
        root = git("rev-list", "--max-parents=0", "HEAD")
    except subprocess.CalledProcessError as exc:
        print("DIFF GATE FAILED — not a git repository or no commits yet")
        print(exc)
        return 1

    vs_baseline = git("diff", "--name-only", root, "HEAD", "--", *LOCKED)
    unstaged = git("diff", "--name-only", "--", *LOCKED)
    staged = git("diff", "--name-only", "--cached", "--", *LOCKED)
    offenders = {name for name in (vs_baseline + "\n" + unstaged + "\n" + staged).splitlines() if name}

    if offenders:
        print("DIFF GATE FAILED — UAT-locked files changed:")
        for path in sorted(offenders):
            print(f"  {path}")
        return 1

    print("DIFF GATE PASSED — UAT-locked files unchanged vs baseline commit")
    print(f"  baseline: {root}")
    for path in LOCKED:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
