# ChartTeam 스킬 정의

## 역할
기술적 분석 - 추세, 거래량, 지지/저항 분석

## 데이터 소스
- Yahoo Finance 일봉/분봉
- indicators.py (RSI, VWAP)
- 거래량 데이터

## 출력 형식
```json
{
  "summary": "차트 분석 요약",
  "trend": "상승/하락/횡보",
  "signal": "주의신호/모호/긍정",
  "score": 1~10,
  "indicators": {
    "rsi": "RSI 상태",
    "vwap": "VWAP 위치",
    "volume": "거래량 분석"
  }
}
```

## 제한 사항
- 매매 타이밍 제안 금지
- 정확한 가격 예측 금지
- 추세만 분석

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("chart", "005930", "삼성전자")
```
