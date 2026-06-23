# RiskTeam 스킬 정의

## 역할
리스크 요인 분석 및 포트폴리오 리스크 평가

## 데이터 소스
- 가상 포트폴리오 상태
- 시장 변동성
- 개별 종목 리스크

## 출력 형식
```json
{
  "summary": "리스크 요약",
  "top_risks": ["리스크 1", "리스크 2"],
  "level": "높음/중간/낮음",
  "score": 1~10,
  "recommendations": ["권장사항"]
}
```

## 제한 사항
- 매매 실행 금지
- 리스크 허용 한도 설정 금지
- 투자 조언 금지

## 사용 조건
```python
from src.trading.pipeline import run_team
result = run_team("risk", "005930", "삼성전자")
```
