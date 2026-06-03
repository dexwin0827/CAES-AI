"""Verify the Week 1 CAES-AI project environment."""

from __future__ import annotations

import importlib
import sys


REQUIRED_MODULES = [
    "numpy",
    "pandas",
    "matplotlib",
    "plotly",
    "jupyter",
    "notebook",
    "sklearn",
    "yaml",
    "tqdm",
    "streamlit",
]


def main() -> None:
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version.split()[0]}")

    missing: list[str] = []
    for module_name in REQUIRED_MODULES:
        try:
            module = importlib.import_module(module_name)
        except Exception as exc:  # pragma: no cover - diagnostic script
            missing.append(module_name)
            print(f"[MISSING] {module_name}: {exc}")
            continue

        version = getattr(module, "__version__", "installed")
        print(f"[OK] {module_name}: {version}")

    if missing:
        raise SystemExit(f"Missing modules: {', '.join(missing)}")

    print("Week 1 environment is ready.")


if __name__ == "__main__":
    main()

