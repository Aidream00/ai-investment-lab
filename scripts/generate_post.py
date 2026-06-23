"""
자동 스크리너 실행 → 블로그 포스트 생성
"""
from __future__ import annotations

import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = PROJECT_ROOT / "blog" / "_posts"
DATA_DIR = PROJECT_ROOT / "data"


def run_screener(screener_path: str, screener_name: str) -> str:
    today = datetime.date.today().isoformat()
    slug = screener_name.replace(" ", "-").replace("/", "-")
    report_path = DATA_DIR / f"{today}-{slug}.md"

    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT)
    subprocess.run(
        [sys.executable, screener_path],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )

    # screeners/base.py 는 data/volume_spike_report.md 로 저장
    expected = DATA_DIR / "volume_spike_report.md"
    if not expected.exists():
        print("Report not generated")
        return ""

    final_path = POSTS_DIR / f"{today}-{slug}.md"
    shutil.copy2(expected, final_path)
    return str(final_path)


if __name__ == "__main__":
    path = run_screener(
        str(PROJECT_ROOT / "screeners" / "base.py"),
        "거래량 급증 스크리너",
    )
    print("Generated:", path)
