"""한 번에 전체 흐름을 검증하는 디버그 스크립트."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.analysis.llm_client import generate
from src.memory.memory import init_db
from src.trading.virtual_portfolio import Portfolio
from src.trading.simulator import VirtualTrader, PriceData
from src.pipeline.dart_collector import search_corporates, get_financial_statement


def log(step: str, *args: object) -> None:
    msg = " ".join(str(a) for a in args)
    print(f"[DBG] {step}: {msg}", flush=True)


def main() -> int:
    init_db()
    corps = search_corporates("삼성전자")
    target = next((c for c in corps if c.get("stock_code")), None)
    log("target", target)
    corp_code = target["corp_code"]
    stock_code = target["stock_code"]
    stock_name = target["corp_name"]

    start = time.time()
    fin = get_financial_statement(corp_code, bsns_year="2024")
    log("fin_status", fin.get("status"), "len", len(str(fin)), "sec", round(time.time() - start, 2))

    prompt = (
        "당신은 한국 주식 재무 분석 전문가입니다. JSON으로만 답변하세요.\n"
        f"종목: {stock_name}\n"
        f"데이터 길이: {len(str(fin))}\n"
        "형식: {\"overall\":\"강매수/매수/관망/매도/강매도\",\"score\":1~10,\"reason\":\"핵심 판단 근거\"}"
    )
    log("llm_start")
    start = time.time()
    raw = generate(prompt, max_tokens=200, context_length=2048, use_gpu=False)
    log("llm_end", "len", len(raw), "sec", round(time.time() - start, 2))
    log("llm_head", raw[:200])

    price_data = [
        PriceData("2024-01-02", 64000, 65000, 63000, 64500, 100000),
        PriceData("2024-01-03", 64800, 66000, 64000, 65500, 120000),
        PriceData("2024-01-04", 65500, 67000, 64800, 66800, 150000),
        PriceData("2024-01-05", 67000, 68500, 66000, 67500, 180000),
        PriceData("2024-01-08", 68000, 69000, 67000, 68200, 160000),
    ]

    analysis = {"stock": stock_name, "code": stock_code, "raw": raw}

    log("trader_create")
    trader = VirtualTrader(initial_capital=10_000_000)
    log("trader_created")

    log("simulate_start")
    result = trader.simulate(price_data, stock_code, stock_name, analysis)
    log("simulate_end")

    perfs = trader.get_performance_summary()
    print("=== PERFORMANCE ===")
    print(json.dumps(perfs, ensure_ascii=False, indent=2))
    print("=== BACKTEST ===")
    print(
        f"초기자본: {result.initial_capital:,.0f}\n"
        f"최종자산: {result.final_value:,.0f}\n"
        f"총수익률: {result.total_return_pct:+.2f}%\n"
        f"승률: {result.win_rate:.2f}%\n"
        f"거래수: {result.num_trades}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
