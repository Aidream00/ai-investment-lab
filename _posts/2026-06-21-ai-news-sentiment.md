---
description: ""
title: "AI 기반 뉴스 감성 분석으로 매매 타이밍 잡는 법"
date: 2026-06-21 17:15:00 +0900
categories: [AI, 투자AI, 뉴스분석, 감성분석]
---

오늘 시장이 왜 움직였는지 모르면 내일도 불안합니다. **AI 감성 분석**으로 뉴스와 공시의 긍정/부정 신호를 자동으로 분류하면, 매매 타이밍에 대한 객관적 근거가 생깁니다.

## 뉴스 감성 분석의 원리

1. 키워드 기반: "실적호조", "배당증액" 등 긍정/부정 단어 사전
2. LLM 기반: 뉴스 본문을 AI가 판단 (더 정확하지만 연산량 많음)
3. 시계열 분석: 특정 기업 뉴스 감성 점수의 이동평균 추이

## 간단한 감성 스코어 예시 (키워드 기반)

```python
POSITIVE = ['실적호조', '배당증액', '신제품출시', '수주', '흑자전환']
NEGATIVE = ['적자전환', '배당삭감', '리콜', '소송', '구조조정']

def sentiment_score(text: str) -> int:
    score = 0
    for word in POSITIVE:
        score += text.count(word) * 2
    for word in NEGATIVE:
        score -= text.count(word) * 2
    return score
```

## LLM을 활용한 고급 분석 (Ollama)

```python
import ollama

def analyze_with_llm(news_title: str) -> str:
    prompt = f"""다음 뉴스 제목을 투자 관점에서 분석하세요.
    - 긍정/부정/중립 분류
    - 영향도: 높음/중간/낮음
    - 2문장 이내로 요약

    뉴스: {news_title}"""

    resp = ollama.chat(model='llama3.1:latest', messages=[{'role': 'user', 'content': prompt}])
    return resp['message']['content']
```

## 실제 활용: 매일 아침 뉴스 요약

PCS-core의 cron 기능과 결합하면 매일 아침 8시, 전날 주요 뉴스 요약을 Telegram으로 받을 수 있습니다.

```python
# cron 루틴 예시

def morning_news_briefing():
    headlines = fetch_latest_news(codes=['005930', '000660'])
    summary = "\n".join([analyze_with_llm(h) for h in headlines])
    send_telegram(f"☀️ 아침 브리핑\n{summary}")
```

---

## 장점과 한계

| 장점 | 한계 |
|---|---|
| 뉴스 속도 빠름 | 단일 뉴스로는 방향 모호 |
| 24시간 자동화 | 긍정·부정 단어 사전 보정 필요 |
| 텔레그램·대시보드 연동 | API 장애 대비 필요 |

---

**다음 글**에서는 여기까지 배운 내용을 종합해 **단기 이벤트 주도 투자** 전략을 제안합니다.
