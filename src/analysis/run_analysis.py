"""간단한 투자 분석 파이프라인
- 검색 -> 재무조회 -> LLM분석 -> 메모리에 저장
"""
from __future__ import annotations

import json
from typing import Any, Dict, Optional

from src.pipeline.dart_collector import search_corporates, get_financial_statement
from src.analysis.llm_client import generate as llm_generate
from src.memory.memory import init_db, save_analysis


ANALYSIS_PROMPT = """당신은 한국 주식 재무 분석 전문가입니다.

종목: {stock_name}

재무 데이터:
{financial_text}

이 데이터를 바탕으로 투자 의견을 JSON으로 답변하세요.
형식:
{{"overall":"강매수/매수/관망/매도/강매도","score":1~10,"reason":"핵심 판단 근거","risks":["리스크 포인트"]}}"""


def dump(step: str, obj: object) -> None:
    snapshot = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, default=str)
    print(f"[STEP] {step} :: {snapshot[:500]}", flush=True)


def run_analysis(corp_name: str, year: str = "2024") -> Dict[str, Any]:
    corps = search_corporates(corp_name)
    dump("search", f"count={len(corps)}")
    if not corps:
        return {"error": f"기업을 찾을 수 없습니다: {corp_name}"}
    target = next((c for c in corps if c.get("stock_code")), None)
    dump("target", target)
    if not target:
        return {"error": f"상장 기업이 아닙니다: {corp_name}"}
    corp_code = target["corp_code"]
    stock_name = target["corp_name"]
    stock_code = target["stock_code"]

    fin = get_financial_statement(corp_code, bsns_year=year)
    dump("finish_status", fin.get("status", "?"))
    fin_text = str(fin)
    if not fin_text or fin_text == "{}":
        fin_text = "재무 데이터 없음"

    prompt = ANALYSIS_PROMPT.format(stock_name=stock_name, financial_text=fin_text[:2000])
    dump("prompt_len", len(prompt))
    raw = llm_generate(
        prompt,
        temperature=0.2,
        max_tokens=400,
        context_length=4096,
        use_gpu=False,
    )
    dump("llm_response", raw)

    init_db()
    save_analysis(
        stock_code=stock_code,
        stock_name=stock_name,
        analysis_type="재무",
        data={"raw": raw, "dart": fin},
        summary=raw[:120],
        recommendation=stock_name,
    )
    dump("saved", stock_code)

    return {"stock": stock_name, "code": stock_code, "raw": raw}


if __name__ == "__main__":
    result = run_analysis("삼성전자", year="2024")
    print(result.get("error") or result.get("raw"))
