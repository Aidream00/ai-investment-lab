# 팀 파이프라인 실행 가이드

## 팀 목록
```
news        : 뉴스 감성 분석
dart        : 공시 중요도 분류
financial   : 재무지표 해석
chart       : 기술적 분석
risk        : 리스크 평가
audit       : 감사·원인 분석
evaluate    : 성과 평가
improve     : 전략 개선 제안
committee   : 전체 팀 종합 리포트
```

## CLI 실행
```bash
# 전체 팀 실행 (종합 리포트)
cd /home/seosj/ai-investment-lab && . .venv/bin/activate && \
PYTHONPATH=/home/seosj/ai-investment-lab python3 -m src.trading.pipeline

# 단일 팀 만 실행
cd /home/seosj/ai-investment-lab && . .venv/bin/activate && \
PYTHONPATH=/home/seosj/ai-investment-lab python3 -m src.trading.pipeline news
```

## Python 코드에서 호출
```python
from src.trading.pipeline import run_all_teams, run_team

# 전체 팀 실행
result = run_all_teams("005930", "삼성전자", {"거래량": "평균대비 2배"})
print(result)

# 단일 팀 실행
result = run_team("news", "005930", "삼성전자")
print(result)
```

## 반환값 형식
```json
{
  "conclusion": "...",
  "strengths": [],
  "concerns": [],
  "overall_score": 7,
  "team_reports": [
    {"team": "news", "summary": "...", "sentiment": "긍정", "impact": "상", "score": 8}
  ],
  "disclaimer": "이 결과는 참고용이며..."
}
```

## 주의사항
- `src.trading.teams`의 각 함수는 LLM 호출을 하므로 Ollama가 실행 중이어야함
- CPU 과부하시 응답이 느릴 수 있음
- 자동 투자 신호(buy/sell/hold)는 생성하지 않음
