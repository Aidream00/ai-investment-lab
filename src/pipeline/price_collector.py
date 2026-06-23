"""
가격 데이터 수집기 (무료 소스)
- yfinance (Yahoo Finance) 우선
- 실패시 Investpy 백업
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional

try:
    import yfinance as yf
    HAS_YFINANCE = True
except ImportError:
    HAS_YFINANCE = False

try:
    import investpy
    HAS_INVESTPY = True
except ImportError:
    HAS_INVESTPY = False

from src.trading.backtest import PriceData


def _to_price_data(df, symbol: str) -> List[PriceData]:
    rows: List[PriceData] = []
    for date, row in df.iterrows():
        rows.append(
            PriceData(
                date=date.strftime("%Y-%m-%d"),
                open=float(row["Open"]),
                high=float(row["High"]),
                low=float(row["Low"]),
                close=float(row["Close"]),
                volume=int(row["Volume"]),
            )
        )
    return rows


def fetch_yahoo(symbol: str, period: str = "3mo") -> List[PriceData]:
    if not HAS_YFINANCE:
        raise RuntimeError("yfinance가 설치되어 있지 않습니다.")
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period)
    if hist.empty:
        raise ValueError(f"데이터가 비어 있습니다: {symbol}")
    return _to_price_data(hist, symbol)


def fetch_kr_stock(stock_code: str, years: int = 1) -> List[PriceData]:
    suffix = ".KS" if int(stock_code) >= 10000 else ".KQ"
    symbol = f"{stock_code}{suffix}"
    period = f"{max(1, years)}y"
    print(f"[데이터] Yahoo Finance에서 {symbol} ({period}) 조회 중...")
    return fetch_yahoo(symbol, period=period)


if __name__ == "__main__":
    import sys
    code = sys.argv[1] if len(sys.argv) > 1 else "005930"
    data = fetch_kr_stock(code, years=1)
    print(f"총 {len(data)}건:")
    for d in data[:5]:
        print(d)
    print("...")
    for d in data[-3:]:
        print(d)
