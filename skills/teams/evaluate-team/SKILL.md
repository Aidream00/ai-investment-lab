# EvaluateTeam 스킬 정의

## 역할
투자 성과 측정 및 지표 평가

## 데이터 소스
- 거래 기록
- 백테스트 결과
- 벤치마크 데이터

## 출력 형식
```json
{
  "summary": "평가 요약",
  "metrics": {
    "win_rate": "승률",
    "sharpe_ratio": "샤프비",
    "mdd": "최대손실",
    "avg_profit": "평균수익"
  },
  "grade": "S/A/B/C/D",
  "score": 1~10
}
```

## 제한 사항
- 예측 금지
- 투자 조언 금지
- 미래 성과 보장 금지

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("evaluate", "005930", "삼성전자")
```
