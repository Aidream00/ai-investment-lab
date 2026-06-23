# FinancialTeam 스킬 정의

## 역할
재무지표 해석 및 건전성 평가

## 데이터 소스
- DART 재무제표
- Yahoo Finance PER/PBR
- 자체 계산 지표

## 출력 형식
```json
{
  "summary": "재무 분석 요약",
  "per_analysis": "PER 해석",
  "pbr_analysis": "PBR 해석",
  "roe_analysis": "ROE 해석",
  "debt_analysis": "부채비율 해석",
  "growth_analysis": "성장성 분석",
  "overall": "투자 의견: 강매수/매수/관망/매도/강매도",
  "score": 1~10
}
```

## 제한 사항
- 수치 예측 금지
- 투자 조언 금지
- 동종업계 비교시 명시

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("financial", "005930", "삼성전자")
```
