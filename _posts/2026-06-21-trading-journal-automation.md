---
description: ""
title: "투자 일지 자동화 — Telegram 챗봇으로 매매 기록을 남기는 방법"
date: 2026-06-21 16:55:00 +0900
categories: [자동화, Telegram, 투자일지, 업무효율화]
---

"내가 왜 그때 샀을까?" — 혼자만의 기억에 의존하면 정확한 원인을 잊기 쉽습니다. **Telegram 봇 + 로컬 DB**로 매매 일지를 자동 기록하면 투자 패턴이 명확해집니다.

## 동작 흐름

```
매수/매도 판단 → Telegram 봇에 기록 저장 → PCS DB 보관 → 주간 리포트 자동 생성
```

## 구현 예시 (간단한 봇)

```python
import requests, sqlite3
from datetime import datetime

def log_trade(action, code, price, reason):
    bot_token = "YOUR_TOKEN"
    chat_id = "YOUR_CHAT_ID"
    text = f"{action} @ {code} | {price:,}원 | {reason}"
    
    # 1) 텔레그램 전송
    requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage",
                  data={"chat_id": chat_id, "text": text})
    
    # 2) DB 저장
    db = sqlite3.connect("trades.db")
    db.execute("INSERT INTO trades VALUES (?,?,?,?,?)",
               (datetime.now().isoformat(), action, code, price, reason))
    db.commit()
    db.close()
```

## 텔레그램 활용 포인트

- 클라이언트가 이미 Telegram을 쓰고 있으므로 별도 앱 설치 불필요
- `/buy`, `/sell`, `/note` 명령으로 빠르게 기록
- 주간 자동 리포트와 연동하면 **투자 성향 분석**도 가능

## 주간 자동 리포트 예시

```python
def weekly_report():
    db = sqlite3.connect("trades.db")
    rows = db.execute("SELECT * FROM trades WHERE date >= date('now', '-7 days')").fetchall()
    report = "# 주간 매매 리포트\n\n"
    for r in rows:
        report += f"- {r[0]} | {r[1]} {r[2]} | {r[3]:,}원\n"
    return report
```

---

## 확장 아이디어

- PCS-core의 `advisor` 기능과 연동: trade 기록을 바탕으로 다음 주 전략 제안
- 이미지 차트 첨부 기능: 매수/매도 당일 차트 이미지를 Telegram에 전송
- `/stats` 명령: 승률, 손익비, 최대손실 대시보드

---

투자 일지는 단순 기록이 아니라 **자신의 전략을 객관적으로 보는 도구**입니다. 다음 글에서는 투자에서 감정을 관리하는 방법을 다루겠습니다.
---

<h2>관련 상품 추천 (제휴 링크)</h2>
<p>투자 자동화와 수익화에 도움이 되는 관련 상품을 확인해보세요.</p>
<ul>
<li><a href="https://www.coupang.com/np/search?q=%ED%88%AC%EC%9E%90+%EC%9E%90%EB%8F%99%ED%99%94&channel=user&partnerCode=AF8059347" target="_blank" rel="noopener">투자 자동화</a></li>
<li><a href="https://www.coupang.com/np/search?q=%EC%A3%BC%EC%8B%9D+%ED%88%AC%EC%9E%90+%EC%B1%85&channel=user&partnerCode=AF8059347" target="_blank" rel="noopener">주식 투자 책</a></li>
<li><a href="https://www.coupang.com/np/search?q=ETF+%ED%88%AC%EC%9E%90&channel=user&partnerCode=AF8059347" target="_blank" rel="noopener">ETF 투자</a></li>
<li><a href="https://www.coupang.com/np/search?q=%EC%9E%AC%ED%85%8C%ED%81%AC+%EC%B1%85&channel=user&partnerCode=AF8059347" target="_blank" rel="noopener">재테크 책</a></li>
</ul>
<p><small>이 링크를 통해 구매시 소정의 수수료가 발생할 수 있습니다.</small></p>

<!-- AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"></script>
<ins class="adsbygoogle" style="display:block" data-ad-client="ca-host-pub-1556223355139109" data-ad-slot="AUTO" data-ad-format="auto" data-full-width-responsive="true"></ins>
<script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
