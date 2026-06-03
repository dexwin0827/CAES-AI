"""Run the complete Week 1 CAES-AI minimum loop."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PYTHON = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"
JUPYTER = PROJECT_ROOT / ".venv" / "Scripts" / "jupyter.exe"


def run(command: list[str], env: dict[str, str] | None = None) -> None:
    print(f"\n> {' '.join(command)}")
    subprocess.run(command, cwd=PROJECT_ROOT, check=True, env=env)


def jupyter_env() -> dict[str, str]:
    env = os.environ.copy()
    env["IPYTHONDIR"] = str(PROJECT_ROOT / ".ipython")
    env["JUPYTER_CONFIG_DIR"] = str(PROJECT_ROOT / ".jupyter" / "config")
    env["JUPYTER_DATA_DIR"] = str(PROJECT_ROOT / ".jupyter" / "data")
    env["JUPYTER_RUNTIME_DIR"] = str(PROJECT_ROOT / ".jupyter" / "runtime")
    for key in ["IPYTHONDIR", "JUPYTER_CONFIG_DIR", "JUPYTER_DATA_DIR", "JUPYTER_RUNTIME_DIR"]:
        Path(env[key]).mkdir(parents=True, exist_ok=True)
    return env


def main() -> None:
    run([str(PYTHON), "scripts/verify_environment.py"])
    run([str(PYTHON), "src/data_generation/generate_week1_normal.py"])
    run([str(PYTHON), "src/visualization/plot_week1_overview.py"])
    run([str(PYTHON), "scripts/create_week01_notebook.py"])
    run(
        [
            str(JUPYTER),
            "nbconvert",
            "--to",
            "notebook",
            "--execute",
            "notebooks/week01_data_overview.ipynb",
            "--output",
            "week01_data_overview_executed.ipynb",
            "--output-dir",
            "notebooks",
        ],
        env=jupyter_env(),
    )
    print("\nWeek 1 pipeline completed.")


if __name__ == "__main__":
    if not PYTHON.exists():
        raise SystemExit(f"Python interpreter not found: {PYTHON}")
    if not JUPYTER.exists():
        raise SystemExit(f"Jupyter executable not found: {JUPYTER}")
    main()

