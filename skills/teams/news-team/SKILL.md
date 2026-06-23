# NewsTeam 스킬 정의

## 역할
시장 심리 분석 - 뉴스 감성 분석 및 주요 이벤트 추출

## 데이터 소스
- RSS 피드 (한국 경제 뉴스)
- 웹 검색 결과
- 제공되는 뉴스 텍스트

## 출력 형식
```json
{
  "summary": "2~3문장 요약",
  "sentiment": "긍정/부정/중립",
  "impact": "상/중/하",
  "score": 1~10,
  "key_events": ["주요 이벤트 1", "주요 이벤트 2"]
}
```

## 제한 사항
- buy/sell/hold 판단 금지
- 투자 조언 금지
- 출처 불확실시 "데이터 없음" 표시

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("news", "005930", "삼성전자")
```
