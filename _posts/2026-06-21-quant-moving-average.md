---
description: ""
title: "퀀트 전략 입문: 이동평균선 골드크로스 실전 구현"
date: 2026-06-21 16:30:00 +0900
categories: [퀀트, 전략, 이동평균선, 코딩]
---

이동평균선은 가장 오래된 기술적 지표 중 하나이지만, 여전히 강력한 신호를 제공합니다. 특히 **단기선이 장기선을 상향 돌파하는 골드크로스**는 매수 신호로 널리 쓰입니다. 이 글에서는 Python + FinanceDataReader로 실제 구현합니다.

## 왜 이동평균선인가?

1. **직관적 이해**: 추세를 시각적으로 파악하기 쉬움
2. **검증된 역사**: 수십년간 백테스트된 수많은 전략의 기초
3. **조합 가능성**: RSI, 볼린저 밴드, MACD와 혼합해 정확도 향상

## 핵심 개념

### 단순이동평균 (SMA)

```python
df['sma20'] = df['Close'].rolling(20).mean()
df['sma60'] = df['Close'].rolling(60).mean()
```

### 골드크로스 / 데드크로스 조건

```python
prev = df.iloc[-2]   # 전일
last = df.iloc[-1]   # 금일

golden_cross = prev['sma20'] < prev['sma60'] and last['sma20'] > last['sma60']
dead_cross   = prev['sma20'] > prev['sma60'] and last['sma20'] < last['sma60']
```

## 거래량 필터 추가

골드크로스만으로는 잡음이 많습니다. **거래량 확인**을 추가하면 신뢰도가 크게 오릅니다.

```python
avg_volume = df['Volume'].rolling(20).mean().iloc[-1]
volume_surge = last['Volume'] > avg_volume * 1.5
```

평소보다 1.5배 이상 거래가 터졌다면, 추세 전환에 돈이 몰리고 있다는 뜻입니다.

## Python 전체 구현

```python
import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime

def moving_average_screener(start='2024-01-01', top_n=20):
    stocks = fdr.StockListing('KOSPI')
    end = datetime.today().strftime('%Y-%m-%d')
    candidates = []

    for _, row in stocks.head(100).iterrows():
        code = row['Code']
        try:
            df = fdr.DataReader(code, start, end)
            if df.empty and len(df) < 60:
                continue

            df['ma20'] = df['Close'].rolling(20).mean()
            df['ma60'] = df['Close'].rolling(60).mean()

            if len(df) < 2:
                continue
            prev, last = df.iloc[-2], df.iloc[-1]
            avg_vol = df['Volume'].rolling(20).mean().iloc[-1]

            if prev['ma20'] < prev['ma60'] and last['ma20'] > last['ma60']:
                if last['Volume'] > avg_vol * 1.5:
                    candidates.append({
                        'code': code,
                        'name': row['Name'],
                        'close': last['Close'],
                        'volume': last['Volume'],
                    })
        except Exception:
            continue

    return pd.DataFrame(candidates)
```

## 극단화된 골드크로스 회피하기

골드크로스가 반드시 상승장 시작은 아닙니다. 횡보장에서의 교차는 **양봉 시그널**이 될 수 있습니다. 다음을 추가로 확인하세요:
- 60일선 기울기(상승 중인지)
- 전체 시장 지수와의 상대 강도
- 5일선과의 괴리율(과매수 확인)

---

## 마치며

이동평균선은 단순하지만, **다른 지표와의 조합**으로 강력해집니다. 다음 글에서는 RSI를 함께 사용해 과매수 구간을 필터링하는 방법을 소개합니다.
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
