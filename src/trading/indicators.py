"""
보조지표 계산 모듈 (단타/중단기 분석용)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class PriceBar:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


def rsi(prices: List[float], period: int = 14) -> Optional[float]:
    if len(prices) < period + 1:
        return None
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    gains = [max(d, 0.0) for d in deltas]
    losses = [-min(d, 0.0) for d in deltas]
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def vwap(bars: List[PriceBar]) -> Optional[float]:
    if not bars:
        return None
    num = sum((bar.close * bar.volume) for bar in bars)
    den = sum(bar.volume for bar in bars)
    if den == 0:
        return None
    return num / den


def avg_volume(bars: List[PriceBar], period: int = 20) -> Optional[float]:
    if len(bars) < period:
        return None
    recent = bars[-period:]
    return sum(bar.volume for bar in recent) / period


def volume_spike(bars: List[PriceBar], current_volume: int, period: int = 20) -> Optional[float]:
    avg = avg_volume(bars, period)
    if avg is None or avg == 0:
        return None
    return current_volume / avg
