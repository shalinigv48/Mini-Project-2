"""Local CI: lint → unit tests (coverage) → regression → diff gate."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def step(title: str, args: list[str]) -> None:
    print(f"\n=== {title} ===")
    subprocess.check_call(args, cwd=ROOT)


def main() -> int:
    step("1. lint (flake8)", [PY, "-m", "flake8", "app", "tests", "scripts"])
    step(
        "2. unit tests + coverage (promotion_uplift >= 80%)",
        [
            PY, "-m", "pytest",
            "tests/test_promotion_uplift.py",
            "tests/test_promotion_uplift_api.py",
            "--cov=app.promotion_uplift",
            "--cov-report=term-missing",
            "--cov-fail-under=80",
        ],
    )
    step(
        "3. regression suite (UAT baseline)",
        [
            PY, "-m", "pytest",
            "tests/test_baseline_forecast.py",
            "tests/test_forecast_api.py",
        ],
    )
    step("4. diff gate (UAT-locked files)", [PY, "scripts/diff_gate.py"])
    print("\nCI GATE GREEN — lint, tests, regression, diff gate")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from exc
