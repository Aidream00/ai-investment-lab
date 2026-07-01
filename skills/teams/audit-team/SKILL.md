# AuditTeam 스킬 정의

## 역할
거래·분석 기록 검토 및 원인 분석

## 데이터 소스
- 과거 거래 기록
- 분석 결과 로그
- 시장 상황 데이터

## 출력 형식
```json
{
  "summary": "감사 요약",
  "issues": ["발견된 문제 1", "발견된 문제 2"],
  "fixes": ["개선 제안 1", "개선 제안 2"],
  "score": 1~10,
  "root_cause": "근본 원인"
}
```

## 제한 사항
- 새로운 전략 생성 금지
- 자동 수정 적용 금지
- 투자 조언 금지

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("audit", "005930", "삼성전자")
```
