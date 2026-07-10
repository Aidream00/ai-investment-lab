---
description: ""
title: "개인 자산 대시보드 구축 — PCS-core와 연동한 투자 현황 한눈에 보기"
date: 2026-06-21 17:10:00 +0900
categories: [개인금융, 대시보드, 자산관리, PCS]
---

ETF 포트폴리오를 만들었으면, 매일 확인하는 습관이 중요합니다. 이 글에서는 **PCS-core의 `portfolio` 기능**을 활용해 개인 자산 현황을 한눈에 보는 대시보드를 구축합니다.

## 대시보드 필수 항목

1. **현금 + 계좌 잔고**
2. **보유 ETF 가격/수량/평가액**
3. **배당 예정 금액**
4. **포트폴리오 수익률**
5. **자산 배분 비율**

## PCS-core 연동 구조

```
FinanceDataReader (실시간 가격)
    ↓
PCS /portfolio API (평가액 계산)
    ↓
Hermes Cron (일일 1회 갱신)
    ↓
Telegram / 대시보드 (조회)
```

## 간단한 파이썬 스크립트

```python
import sqlite3
from pcs.portfolio import PortfolioEngine

# 포트폴리오 조회

engine = PortfolioEngine()
summary = engine.get_summary()
print(f"총 평가액: {summary['total']:,}")
print(f"현금 비중: {summary['cash_ratio']:.1f}%")
```

## Telegram에서 한눈에 보기

PCS-core가 제공하는 `/portfolio` 명령으로, 모바일에서도 현재 포트폴리오 상태를 확인할 수 있습니다.

```bash
curl http://127.0.0.1:8000/portfolio
```

출력 예시:
```
포트폴리오 요약 (2026-06-21)
- 현금: 500만원 (10%)
- KODEX200: 3,200만원 (64%)
- TIGER배당성장: 800만원 (16%)
- 총 수익률: +4.2%
```

---

## 결론

자산 관리는 복잡한 게 아니라 **매일 1분씩 확인**하는 습관입니다. PCS-core를 central hub로 삼으면 자산, 일정, 작업을 한 번에 관리할 수 있습니다.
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
