"""한 종목으로 가상매매 전체 흐름 검증 스크립트."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.analysis.llm_client import generate
from src.memory.memory import init_db, get_recent_analyses, save_trade, save_memory, save_analysis
from src.trading.virtual_portfolio import Portfolio
from src.trading.simulator import VirtualTrader, PriceData
from src.pipeline.dart_collector import search_corporates, get_financial_statement


def main() -> int:
    init_db()
    corps = search_corporates("삼성전자")
    target = next((c for c in corps if c.get("stock_code")), None)
    if not target:
        print("기업 검색 실패")
        return 1
    corp_code = target["corp_code"]
    stock_code = target["stock_code"]
    stock_name = target["corp_name"]

    fin = get_financial_statement(corp_code, bsns_year="2024")
    fin_text = str(fin)

    prompt = f"""당신은 한국 주식 재무 분석 전문가입니다. 아래 데이터를 바탕으로 JSON으로만 답변하세요.
종목: {stock_name}
재무 데이터:
{fin_text[:3500]}
형식:
{{"overall":"강매수/매수/관망/매도/강매도","score":1~10,"reason":"핵심 판단 근거","risks":["리스크 포인트"]}}"""

    raw = generate(prompt, max_tokens=400, context_length=4096, use_gpu=False)

    price_data = [
        PriceData("2024-01-02", 64000, 65000, 63000, 64500, 100000),
        PriceData("2024-01-03", 64800, 66000, 64000, 65500, 120000),
        PriceData("2024-01-04", 65500, 67000, 64800, 66800, 150000),
        PriceData("2024-01-05", 67000, 68500, 66000, 67500, 180000),
        PriceData("2024-01-08", 68000, 69000, 67000, 68200, 160000),
        PriceData("2024-01-09", 68500, 69500, 67800, 68800, 130000),
        PriceData("2024-01-10", 69000, 70500, 68500, 70200, 170000),
        PriceData("2024-01-11", 70000, 71200, 69000, 70800, 190000),
        PriceData("2024-01-12", 71000, 72000, 69500, 69800, 200000),
        PriceData("2024-01-15", 69500, 70800, 68000, 69000, 140000),
        PriceData("2024-01-16", 68500, 69200, 67000, 67800, 110000),
        PriceData("2024-01-17", 67200, 68000, 66000, 66800, 130000),
        PriceData("2024-01-18", 66500, 67200, 65000, 65800, 120000),
        PriceData("2024-01-19", 66000, 66800, 64500, 65200, 110000),
        PriceData("2024-01-22", 65500, 66000, 63800, 64200, 100000),
    ]

    analysis = {"stock": stock_name, "code": stock_code, "raw": raw, "dart": fin_text}
    save_analysis(stock_code, stock_name, "종합", analysis, summary=raw[:120], recommendation=raw[:60])

    trader = VirtualTrader(initial_capital=10_000_000)
    result = trader.simulate(price_data, stock_code, stock_name, analysis)

    perfs = trader.get_performance_summary()
    print("=== 가상 매매 시나리오 결과 ===")
    print(json.dumps(perfs, ensure_ascii=False, indent=2))
    print("\n=== 백테스트 ===")
    print(f"초기자본: {result.initial_capital:,.0f}")
    print(f"최종자산: {result.final_value:,.0f}")
    print(f"총수익률: {result.total_return_pct:+.2f}%")
    print(f"승률: {result.win_rate:.2f}%")
    print(f"거래수: {result.num_trades}")

    print("\n오늘의 판단 일부:")
    print(raw[:500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
