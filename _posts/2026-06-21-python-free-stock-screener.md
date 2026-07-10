---
description: ""
title: "파이썬으로 만드는 무료 주식 스크리너 — 퀀트 전략 초보 가이드"
date: 2026-06-21 16:10:00 +0900
categories: [퀀트, 파이썬, 스크리너, 무료전략]
---

"주식 투자에서 가장 비싼 실수는 감정으로 매수하는 것"이라는 말이 있습니다. 퀀트 스크리너는 감정을 배제하고 **데이터 기반 종목 선정**을 가능하게 합니다. 이 글에서 파이썬과 무료 데이터로 간단한 스크리너를 구축합니다.

## 스크리너의 핵심 원리

1. 여러 종목의 지표를 한 번에 계산
2. 조건에 맞는 종목만 필터링
3. 리밸런싱 주기 유지

## 필요한 라이브러리

```bash
pip install pandas FinanceDataReader numpy
```

## 기본 스크리너 코드

```python
import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta

def screen(kospi_range=('2024-01-01', '2025-06-21'), top_n=20):
    # 전체 종목 리스트
    stocks = fdr.StockListing('KOSPI')
    results = []
    
    end_date = datetime.today().strftime('%Y-%m-%d')
    for code in stocks['Code'][:100]:  # 예시: 상위 100개만
        try:
            df = fdr.DataReader(code, '2024-01-01', end_date)
            if len(df) < 60:
                continue
            
            # 20일, 60일 이동평균
            df['ma20'] = df['Close'].rolling(20).mean()
            df['ma60'] = df['Close'].rolling(60).mean()
            
            last = df.iloc[-1]
            prev = df.iloc[-2]
            
            # 골드크로스 + 거래량 증가 조건
            if prev['ma20'] < prev['ma60'] and last['ma20'] > last['ma60']:
                if last['Volume'] > df['Volume'].rolling(20).mean().iloc[-1] * 1.5:
                    results.append({
                        'code': code,
                        'name': stocks[stocks['Code']==code]['Name'].values[0],
                        'close': last['Close'],
                    })
        except Exception as e:
            continue
    
    return pd.DataFrame(results)
```

## 결과 해석과 활용

스크리너가 추출한 종목은 **단기 모멘텀 + 거래량 확인**을 모두 만족하는 후보입니다. 즉, 이동평균선 골드크로스가 발생하면서 평균 거래량보다 1.5배 이상 거래가 집중된 종목을 의미합니다.

이 결과를 그대로 매수 신호로 쓰기보다는, **추가 검증**을 거치는 게 안전합니다:
- 해당 종목의 뉴스/공시 확인
- RV, PER 등 펀더멘털 체크
- 투자 기간과 목표 수익률 설정

## 블로그 자동화 연결

스크리너 실행 결과를 자동으로 Markdown 리포트로 변환하면, 블로그 포스트로 바로 게시할 수 있습니다. 다음은 간단한 자동화 예시입니다:

```python
def save_report(df: pd.DataFrame, name: str, path: str):
    lines = [f"# {name} 결과 — {datetime.today().date()}", ""]
    lines.append("| 종목명 | 종목코드 | 현재가 |")
    lines.append("|--------|----------|--------|")
    for _, row in df.iterrows():
        lines.append(f"| {row['name']} | {row['code']} | {row['close']:,} |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
```

이렇게 생성된 파일을 `blog/_posts/`로 복사하면 GitHub Pages에 자동 반영됩니다.

## 다음 단계

- 스크리너 결과를 자동 메시지로 받기 (Telegram 봇 연동)
- ETF 버전 스크리너 (배당률 + 모멘텀 필터)
- 백테스트 검증 시스템 추가

---

**주의**: 이 스크리너는 교육 목적입니다. 실제 투자 결정 전, 반드시 충분한 검증을 거치세요. PCS-core와 같은 개인 관리 시스템에 연동해 **자동 매매 의사결정 보조 도구**로 활용하는 것을 추천합니다.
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
