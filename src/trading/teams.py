"""
투자 AI 조직 - 팀별 분석 리포트 생성

각 팀은 투자 판단(buy/sell/hold)이 아니라, 
데이터 기반 분석 리포트를 생성하는 역할이다.

NewsTeam       : 뉴스 감성/영향도 요약
DartTeam       : 공시 중요도 분류
FinancialTeam  : 재무지표 해석
ChartTeam      : 기술적 분석 요약
RiskTeam       : 리스크 요인 정리
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.analysis.llm_client import generate as llm_generate


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class TeamReport:
    team: str
    summary: str
    sentiment: str = "중립"
    impact: str = "중"
    score: int = 5
    details: Dict[str, Any] = field(default_factory=dict)


def _safe_int(value: Any, default: int = 5) -> int:
    try:
        v = int(value)
        return max(1, min(10, v))
    except Exception:
        return default


def _trim(text: str, limit: int = 1200) -> str:
    if not text:
        return ""
    text = str(text)
    return text[:limit] + ("..." if len(text) > limit else "")


# ---------------------------------------------------------------------------
# 뉴스팀
# ---------------------------------------------------------------------------
def news_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 뉴스 분석 전문가입니다. 아래 시장/뉴스 정보를 분석해 리포트를 작성하세요.

[정보]
{_trim(json.dumps(context, ensure_ascii=False), 3000)}

요청 형식:
1. summary: 2~3문장 요약
2. sentiment: 긍정/부정/중립
3. impact: 주요 영향도(상/중/하)
4. score: 중요도 1~10

JSON으로만 답변:
{{"summary":"...","sentiment":"...","impact":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data: Dict[str, Any] = _parse_json(raw)
    return TeamReport(
        team="news",
        summary=data.get("summary", raw[:120]),
        sentiment=data.get("sentiment", "중립"),
        impact=data.get("impact", "중"),
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 공시팀
# ---------------------------------------------------------------------------
def dart_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 공시 분석 전문가입니다. 아래 DART/공시 정보를 분석해 중요도와 시사점을 정리하세요.

[정보]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 2~3문장 요약
2. importance: 중요도 A(대)/B(중)/C(소)
3. sentiment: 긍정/부정/중립
4. score: 중요도 1~10

JSON으로만 답변:
{{"summary":"...","importance":"A","sentiment":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="dart",
        summary=data.get("summary", raw[:120]),
        sentiment=data.get("sentiment", "중립"),
        impact=str(data.get("importance", "C")),
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 재무팀
# ---------------------------------------------------------------------------
def financial_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 재무 분석 전문가입니다. 아래 재무/수치 정보를 분석하세요.

[지표]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 투자 관점 핵심 평가
2. strength: 강점 목록
3. weakness: 약점/리스크 목록
4. score: 투자 관점 종합 점수 1~10

JSON으로만 답변:
{{"summary":"...","strength":[],"weakness":[],"score":1}}"""
    raw = llm_generate(prompt, max_tokens=320, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="financial",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 차트팀
# ---------------------------------------------------------------------------
def chart_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 기술적 분석 전문가입니다. 아래 시장 데이터를 분석하세요.

[데이터]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 분석 요약
2. trend: 상승/하락/횡보
3. signal: 주의신호/모호/긍정
4. score: 신호 강도 1~10

JSON으로만 답변:
{{"summary":"...","trend":"...","signal":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="chart",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 리스크팀
# ---------------------------------------------------------------------------
def risk_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 리스크 분석 전문가입니다. 아래 상황을 분석해 주요 리스크 요인을 정리하세요.

[상황]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 리스크 요인 요약
2. top_risks: 주요 리스크 목록
3. level: 높음/중간/낮음
4. score: 리스크 민감도 1~10

JSON으로만 답변:
{{"summary":"...","top_risks":[],"level":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="risk",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 위원회: 여러 팀 리포트를 종합해 정리 (판단은 하지 않고 요약만)
# ---------------------------------------------------------------------------
def committee_summarize(reports: List[TeamReport], conditions: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """여러 팀 리포트를 종합해 조건 기반 투자 분석 리포트를 생성한다.

    - buy/sell/hold 같은 자동 투자 판단은 생성하지 않는다.
    - 제한: 이 결과는 참고용이며 최종 투자 판단은 사용자에게 있다는 문구를 포함한다.
    """
    txt = "\n\n".join(
        f"[{r.team}] {r.summary} | sentiment={r.sentiment} impact={r.impact} score={r.score}"
        for r in reports
    )
    cond_txt = json.dumps(conditions or {}, ensure_ascii=False)
    prompt = f"""당신은 AI 투자 분석 총괄입니다.
아래 각 팀의 분석과 현재 조건을 참고해 투자 분석 리포트를 작성하세요.

[조건]
{cond_txt}

[팀 보고서]
{txt}

요청 형식:
1. conclusion: 종합 코멘트
2. strengths: 긍정 요소 목록
3. concerns: 주의 요소 목록
4. overall_score: 1~10 종합 점수
5. conditions: 사용자 조건 요약
6. disclaimer: "이 결과는 참고용이며 최종 투자 판단은 사용자에게 있습니다." 포함

JSON으로만 답변:
{{"conclusion":"...","strengths":[],"concerns":[],"overall_score":1,"conditions":{{}},"disclaimer":"..."}}"""
    raw = llm_generate(prompt, max_tokens=350, context_length=4096, use_gpu=False)
    return _parse_json(raw)


# ---------------------------------------------------------------------------
# 내부 유틸
# ---------------------------------------------------------------------------
def _parse_json(raw: str) -> Dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("```", 1)[1]
    if text.startswith("json"):
        text = text.split("json", 1)[1]
    text = text.strip("` \n\r")
    start = text.find("{")
    end = text.rfind("}") + 1
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end])
        except Exception:
            pass
    return {"raw": text[:500]}


# ---------------------------------------------------------------------------
# 감사팀
# ---------------------------------------------------------------------------
def audit_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 투자 감사 전문가입니다. 아래 거래·분석 기록을 검토해 원인과 개선점을 정리하세요.

[기록]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 감사 요약
2. issues: 발견된 문제 목록
3. fixes: 개선 제안 목록
4. score: 거래 품질 점수 1~10

JSON으로만 답변:
{{"summary":"...","issues":[],"fixes":[],"score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="audit",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 평가팀
# ---------------------------------------------------------------------------
def evaluate_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 투자 성과 평가 전문가입니다. 아래 거래/전략 데이터를 지표로 평가하세요.

[데이터]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 평가 요약
2. metrics: 주요 지표 설명
3. grade: S/A/B/C/D 등급
4. score: 종합 점수 1~10

JSON으로만 답변:
{{"summary":"...","metrics":"...","grade":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="evaluate",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )


# ---------------------------------------------------------------------------
# 전략개선팀
# ---------------------------------------------------------------------------
def improve_team_analyze(context: Dict[str, Any]) -> TeamReport:
    prompt = f"""당신은 전략 개선 전문가입니다. 아래 백테스트/실적 결과를 참고해 규칙 개선안을 제안하세요.

[결과]
{_trim(json.dumps(context, ensure_ascii=False), 3500)}

요청 형식:
1. summary: 개선 방향 요약
2. suggestions: 개선 제안 목록
3. expected_effect: 기대 효과
4. score: 적용 가능성 1~10

JSON으로만 답변:
{{"summary":"...","suggestions":[],"expected_effect":"...","score":1}}"""
    raw = llm_generate(prompt, max_tokens=300, context_length=3072, use_gpu=False)
    data = _parse_json(raw)
    return TeamReport(
        team="improve",
        summary=data.get("summary", raw[:120]),
        sentiment="중립",
        impact="중",
        score=_safe_int(data.get("score"), 5),
        details=data,
    )
