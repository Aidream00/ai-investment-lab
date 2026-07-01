# ImproveTeam 스킬 정의

## 역할
전략 파라미터 개선 제안

## 데이터 소스
- 백테스트 결과
- 과거 전략 성능
- 시장 변화 패턴

## 출력 형식
```json
{
  "summary": "개선 방향 요약",
  "suggestions": [
    {"param": "RSI 범위", "current": "25-75", "suggested": "30-70", "reason": "..."},
    {"param": "거래량 임계값", "current": "1.5x", "suggested": "1.3x", "reason": "..."}
  ],
  "expected_effect": "기대 효과",
  "score": 1~10
}
```

## 제한 사항
- 자동 적용 금지 (사용자 승인 필요)
- 전략 근본 변경 금지
- 투자 조언 금지

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("improve", "005930", "삼성전자")
```
