"""투자 분석 파이프라인 - 팀별 분석 오케스트레이션"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.trading.teams import (
    TeamReport,
    news_team_analyze,
    dart_team_analyze,
    financial_team_analyze,
    chart_team_analyze,
    risk_team_analyze,
    audit_team_analyze,
    evaluate_team_analyze,
    improve_team_analyze,
    committee_summarize,
)


def run_all_teams(
    stock_code: str,
    stock_name: str,
    conditions: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """모든 팀을 실행하고 위원회 종합 리포트를 반환한다."""
    base: Dict[str, Any] = {
        "stock_code": stock_code,
        "stock_name": stock_name,
        "conditions": conditions or {},
    }

    reports: List[TeamReport] = [
        news_team_analyze(base),
        dart_team_analyze(base),
        financial_team_analyze(base),
        chart_team_analyze(base),
        risk_team_analyze(base),
        audit_team_analyze(base),
        evaluate_team_analyze(base),
        improve_team_analyze(base),
    ]

    committee = committee_summarize(reports=reports, conditions=conditions)
    committee.setdefault("disclaimer", "이 결과는 참고용이며 최종 투자 판단은 사용자에게 있습니다.")
    committee["team_reports"] = [
        {
            "team": r.team,
            "summary": r.summary,
            "sentiment": r.sentiment,
            "impact": r.impact,
            "score": r.score,
            "details": r.details,
        }
        for r in reports
    ]
    return committee


def run_team(
    team: str,
    stock_code: str,
    stock_name: str,
    conditions: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """단일 팀만 실행한다."""
    base: Dict[str, Any] = {
        "stock_code": stock_code,
        "stock_name": stock_name,
        "conditions": conditions or {},
    }
    mapping = {
        "news": news_team_analyze,
        "dart": dart_team_analyze,
        "financial": financial_team_analyze,
        "chart": chart_team_analyze,
        "risk": risk_team_analyze,
        "audit": audit_team_analyze,
        "evaluate": evaluate_team_analyze,
        "improve": improve_team_analyze,
    }
    fn = mapping.get(team)
    if not fn:
        return {"error": f"지원하지 않는 팀: {team}", "available_teams": list(mapping)}
    report = fn(base)
    return {
        "team": report.team,
        "summary": report.summary,
        "sentiment": report.sentiment,
        "impact": report.impact,
        "score": report.score,
        "details": report.details,
    }
