#!/usr/bin/env python3
"""REITValue Pipeline Orchestrator (Step 1 Scoring -> Step 2 Charter, Reports & Dashboard)."""

import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, filename: str):
    spec = spec_from_file_location(name, ROOT / "pipeline" / filename)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    s1 = _load("s1", "01_score_universe.py").run_scoring()
    s2 = _load("s2", "02_build_charter_and_reports.py").run_build()
    print(json.dumps({"universe_count": s1["universe_count"], "outputs": s2}, indent=2))


if __name__ == "__main__":
    main()
