"""Lightweight CLI runner so the pipeline can be invoked from the repo root."""
from __future__ import annotations

import sys
from pathlib import Path
from src.analysis.run_analysis import run_analysis

TARGET = sys.argv[1] if len(sys.argv) > 1 else "삼성전자"
YEAR = sys.argv[2] if len(sys.argv) > 2 else "2024"
result = run_analysis(TARGET, YEAR)
if "error" in result:
    print(result["error"])
    raise SystemExit(1)
print(f"종목: {result['stock']} ({result['code']})")
print(result["raw"])
