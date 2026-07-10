---
description: ""
title: "파이썬 백테스트 입문 — 전략의 과거 성과를 검증하는 방법"
date: 2026-06-21 16:35:00 +0900
categories: [퀀트, 백테스트, 파이썬, Backtrader]
---

아무리 좋은 아이디어라도 과거 데이터에서 검증되지 않으면 쓸모가 없습니다. 백테스트는 전략의 **승률, 기대수익, 최대손실**을 수치로 평가하는 필수 과정입니다.

## 백테스트의 3가지 핵심

| 지표 | 의미 | 이상적 수치 |
|---|---|---|
| **승률** | 수익이 난 거래 비율 | 55%+ |
| **손익비** | 평균 수익 / 평균 손실 | 1.5+ |
| **최대손실(MDD)** | 전략 최악의 하락폭 | -15% 이하 |

## 기본 백테스트 예시 (pandas)

```python
import pandas as pd

def backtest_strategy(df: pd.DataFrame, initial_capital=1_000_000):
    capital = initial_capital
    position = 0  # 보유 주식 수
    trades = []

    for i in range(20, len(df)):
        # 20일선 상향돌파 시 매수
        if position == 0 and df['ma20'].iloc[i] > df['ma60'].iloc[i]:
            buy_price = df['Close'].iloc[i]
            position = capital // buy_price
            capital -= position * buy_price

        # 20일선 하향돌파 시 매도
        elif position > 0 and df['ma20'].iloc[i] < df['ma60'].iloc[i]:
            sell_price = df['Close'].iloc[i]
            capital += position * sell_price
            trades.append({
                'buy': buy_price,
                'sell': sell_price,
                'return': (sell_price - buy_price) / buy_price * 100,
            })
            position = 0

    # 최종 평가
    final_value = capital + position * df['Close'].iloc[-1]
    return {
        'final_value': final_value,
        'return_pct': (final_value - initial_capital) / initial_capital * 100,
        'trades': trades,
    }
```

## 과거 데이터로 검증하기

FinanceDataReader로 삼성전자 2024년 데이터를 가져와 실행하면, 이동평균선 골드크로스 전략의 실제 수익률을 확인할 수 있습니다.

```python
import FinanceDataReader as fdr

df = fdr.DataReader('005930', '2024-01-01', '2025-01-01')
df['ma20'] = df['Close'].rolling(20).mean()
df['ma60'] = df['Close'].rolling(60).mean()

result = backtest_strategy(df)
print(f"수익률: {result['return_pct']:.2f}%")
print(f"거래 횟수: {len(result['trades'])}")
```

## 조심해야 할 함정

1. **과거 적합(Overfitting)**: 너무 구체적인 조건을 넣으면 과거 데이터에는 맞지만 미래에는 안 맞습니다.
2. **생존자 편향(Survivorship Bias)**: 상장폐지된 종목을 제외하면 전략이 더 좋아 보입니다.
3. **수수료/세금 미반영**: 실제 거래에서는 수수료와 세금이 수익을 깎습니다.
4. **lookahead bias**: 미래 정보를 현재 시점에 넣으면 안 됩니다.

---

## 마치며

백테스트는 전략의 **신뢰도를 측정하는 도구**이지, 미래를 보장하는 도구가 아닙니다. 충분한 기간(3~5년)의 데이터로 검증하고, 실제 소액으로 모의투자를 병행하는 게 좋습니다.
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
