---
description: ""
title: "투자 성과 측정 방법 — 제대로 된 평가 지표로 나를 객관적으로 보기"
date: 2026-06-21 17:25:00 +0900
categories: [투자성과, 측정, 평가, 객관성]
---

투자에서 "잘하고 있다"는 느낌은 자주 착각입니다. 객관적인 지표 없이는 **손실을 은폐한 채 잘하는 척**하기 쉽습니다. 이 글에서는 투자 성과를 측정하는 핵심 지표와 평가 방법을 다룹니다.

## 핵심 평가 지표

| 지표 | 의미 | 이상적 수치 |
|---|---|---|
| **수익률** | 기간별 자산 증가율 | 연 +10% 이상 |
| **승률** | 수익이 난 거래 비율 | 55%+ |
| **손익비** | 평균 수익 / 평균 손실 | 1.5 이상 |
| **최대손실(MDD)** | 최악의 하락 폭 | -15% 이하 |
| **샤프 비율** | 위험 대비 수익 | 1.0 이상 |
| **변동성** | 수익률 표준편차 | 낮을수록 좋음 |

## 간단한 평가 스크립트

```python
import pandas as pd

def evaluate(trades):
    df = pd.DataFrame(trades)
    wins = df[df['return'] > 0]
    losses = df[df['return'] < 0]

    win_rate = len(wins) / len(df)
    avg_win = wins['return'].mean() if len(wins) else 0
    avg_loss = abs(losses['return'].mean()) if len(losses) else 0
    profit_ratio = avg_win / avg_loss if avg_loss else 0
    max_dd = df['equity'].min() / df['equity'].max() - 1
    
    return {
        'win_rate': round(win_rate * 100, 1),
        'profit_ratio': round(profit_ratio, 2),
        'max_drawdown': round(max_dd * 100, 1),
    }
```

## 자주 하는 착각

1. **소수 거래의 성공으로 전체를 판단**
2. **수수료·세금을 빼지 않고 수익률 계산**
3. **스톡대 스톡 비교 없이 개별 종목만 봄**

---

## 결론

성과 측정은 **자신의 전략을 개선**하는 첫 단계입니다. 평가 없이는 개선도 없습니다. PCS-core에 거래 기록을 모아두고, 분기별로 점검하는 습관을 만드세요.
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
