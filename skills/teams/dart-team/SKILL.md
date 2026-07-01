# DartTeam 스킬 정의

## 역할
DART 공시 중요도 분류 및 요약

## 데이터 소스
- DART OpenAPI (공시 데이터)
- 기업 코드 XML (118,313건)

## 출력 형식
```json
{
  "summary": "공시 요약",
  "importance": "대/중/소",
  "sentiment": "긍정/부정/중립",
  "key_points": ["핵심 포인트 1", "핵심 포인트 2"],
  "impact": "투자 영향 분석"
}
```

## 제한 사항
- 투자 조언 금지
- 미래 예측 금지
- 공시 내용 외추가 해석 금지

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("dart", "005930", "삼성전자")
```
