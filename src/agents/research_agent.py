"""리서치 에이전트 - 웹 검색, 키워드 조사, 시장 분석"""
from __future__ import annotations

import json
from typing import Any, Dict

from hermes_tools import web_search, web_extract


def research(params: Dict[str, Any]) -> str:
    topic = params.get("topic") or params.get("keyword") or "AI 자동화"
    max_results = int(params.get("max_results") or 5)
    query = params.get("query") or topic

    results = web_search(query=query, limit=max_results)
    if not results or not results.get("data"):
        return json.dumps({"error": "검색 결과 없음", "query": query}, ensure_ascii=False)

    findings: list[dict[str, Any]] = []
    for item in results["data"].get("web", [])[:max_results]:
        findings.append(
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "description": item.get("description"),
            }
        )

    summary = {
        "query": query,
        "result_count": len(findings),
        "findings": findings,
    }
    return json.dumps(summary, ensure_ascii=False, indent=2)
