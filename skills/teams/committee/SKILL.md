# Committee 스킬 정의

## 역할
여러 팀 결과 종합 - 투자 분석 리포트 생성

## 입력
- 각 팀의 TeamReport 리스트
- 사용자 제공 조건 (선택)

## 출력 형식
```json
{
  "conclusion": "종합 코멘트",
  "strengths": ["긍정 요소 1", "긍정 요소 2"],
  "concerns": ["주의 요소 1", "주의 요소 2"],
  "overall_score": 1~10,
  "conditions": {"사용자 조건": "값"},
  "disclaimer": "이 결과는 참고용이며 최종 투자 판단은 사용자에게 있습니다."
}
```

## 제한 사항
- buy/sell/hold 자동 판단 금지
- 매매 신호 생성 금지
- 목표가/손절가 제시 금지
- 투자 조언 금지

## 사용 조건
```python
from src.trading.pipeline import run_all_teams
result = run_all_teams("005930", "삼성전자", {"거래량": "평균대비 2배"})
```

## 운영 원칙
1. 각 팀의 분석을 객관적으로 종합
2. 근거 없는 판단 피하기
3. 모든 출력에 면책 조항 포함
4. 데이터 출처 명시
