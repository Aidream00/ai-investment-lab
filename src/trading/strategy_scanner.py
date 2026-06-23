"""
전종목 스캔 + 백테스트 (전략 자동 탐색)
- 전체 종목을 대상으로 가장 수익률이 높은 전략 파라미터 조합 탐색
- 병렬 처리 + 샘플링으로 시간 절약
"""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.pipeline.dart_collector import search_corporates
from src.pipeline.price_collector import fetch_kr_stock
from src.trading.indicators import rsi, vwap, avg_volume, volume_spike, PriceBar
from src.trading.backtest import Backtester, PriceData
from src.memory.memory import (
    init_db,
    save_memory,
    get_memories,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class StrategyParams:
    rsi_low: int = 30
    rsi_high: int = 70
    vol_spike_min: float = 2.0
    holding_days: int = 3
    stop_loss_pct: float = -3.0
    take_profit_pct: float = 5.0
    min_score: int = 2


@dataclass
class StockResult:
    code: str
    name: str
    params: StrategyParams
    trades: int = 0
    win_rate: float = 0.0
    total_return_pct: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    max_drawdown: float = 0.0
    sharpe: float = 0.0
    error: Optional[str] = None


def _bars_from_rows(rows: List[Any]) -> List[PriceBar]:
    bars: List[PriceBar] = []
    for r in rows:
        bars.append(
            PriceBar(
                date=r.date,
                open=float(r.open),
                high=float(r.high),
                low=float(r.low),
                close=float(r.close),
                volume=int(r.volume),
            )
        )
    return bars


def _trade_signals(
    bars: List[PriceBar],
    params: StrategyParams,
) -> List[Tuple[int, str]]:
    """신호 생성: 0=관망, 1=매수, -1=매도"""
    signals: List[Tuple[int, str]] = []
    closes = [b.close for b in bars]
    score = 0

    for i in range(len(bars)):
        if i < 20:
            signals.append((0, "데이터부족"))
            continue

        r = rsi(closes[: i + 1], 14)
        v = vwap(bars[: i + 1])
        vol = volume_spike(bars[: i + 1], bars[i].volume, 20)

        score = 0
        reason = ""

        if r is not None:
            if r < params.rsi_low:
                score += 1
                reason += f"RSI과매도({r:.1f}) "
            elif r > params.rsi_high:
                score += 1
                reason += f"RSI과매수({r:.1f}) "

        if v is not None:
            if bars[i].close > v:
                score += 1
                reason += "VWAP상향돌파 "
            elif bars[i].close < v:
                score += 1
                reason += "VWAP하향돌파 "

        if vol is not None and vol > params.vol_spike_min:
            score += 1
            reason += f"거래량급증({vol:.1f}x) "

        if score >= params.min_score:
            signals.append((1, reason.strip()))
        elif score <= 1 and i > 0 and signals[i - 1][0] == 1:
            signals.append((-1, reason.strip() or "반전"))
        else:
            signals.append((0, reason.strip() or "관망"))

    return signals


def _run_backtest(
    code: str,
    name: str,
    params: StrategyParams,
    period: str = "3mo",
) -> StockResult:
    try:
        rows = fetch_kr_stock(code, years=1)
        if not rows or len(rows) < 30:
            return StockResult(code=code, name=name, params=params, error="데이터부족")

        bars = _bars_from_rows(rows)
        signals = _trade_signals(bars, params)

        price_data = [
            PriceData(date=b.date, open=b.open, high=b.high, low=b.low, close=b.close, volume=b.volume)
            for b in bars
        ]

        btr = Backtester(initial_capital=10_000_000)

        def strategy(current_idx: int, price_data, portfolio) -> None:
            if current_idx < 0 or current_idx >= len(signals):
                return
            bar = price_data[current_idx]
            sig = signals[current_idx][0]
            if sig == 1 and "target" not in portfolio.positions:
                btr.portfolio.buy("target", name, bar.close, 10, signals[current_idx][1])
            elif sig == -1 and "target" in portfolio.positions:
                btr.portfolio.sell("target", bar.close, reason=signals[current_idx][1] or "반전")

        result = btr.run(price_data, strategy)
        return StockResult(
            code=code,
            name=name,
            params=params,
            trades=int(result.num_trades),
            win_rate=float(result.win_rate),
            total_return_pct=float(result.total_return_pct),
            avg_win=float(result.avg_win),
            avg_loss=float(result.avg_loss),
            max_drawdown=float(result.max_drawdown),
            sharpe=float(result.sharpe_ratio),
        )
    except Exception as e:
        return StockResult(code=code, name=name, params=params, error=str(e)[:120])


def optimize_params(
    code: str,
    name: str,
    param_grid: Optional[List[Dict[str, Any]]] = None,
) -> List[StockResult]:
    if param_grid is None:
        param_grid = [
            {"rsi_low": 30, "rsi_high": 70, "vol_spike_min": 1.3, "min_score": 2},
            {"rsi_low": 35, "rsi_high": 65, "vol_spike_min": 1.5, "min_score": 2},
            {"rsi_low": 25, "rsi_high": 75, "vol_spike_min": 1.2, "min_score": 2},
        ]

    results: List[StockResult] = []
    for p in param_grid:
        params = StrategyParams(**p)
        res = _run_backtest(code, name, params)
        results.append(res)
    return results


def scan_market(
    max_workers: int = 4,
    max_stocks: int = 20,
    period: str = "3mo",
) -> List[StockResult]:
    init_db()
    print(f"[스캔] 최대 {max_stocks} 종목 대상 백테스트 시작 (workers={max_workers})")

    candidates: List[Tuple[str, str]] = []
    try:
        dart = DartCollector()
        for corp in dart.get_all_corporates()[: max_stocks * 3]:
            if corp.get("stock_code"):
                candidates.append((corp["stock_code"], corp["corp_name"]))
                if len(candidates) >= max_stocks:
                    break
    except Exception as e:
        print(f"[스캔] DART 기업 목록 조회 실패: {e}")
        candidates = [("005930", "삼성전자"), ("000660", "SK하이닉스")]

    if not candidates:
        candidates = [("005930", "삼성전자"), ("000660", "SK하이닉스")]

    print(f"[스캔] 대상 종목 {len(candidates)}개 확정")
    best_results: List[StockResult] = []

    def _process(code_name: Tuple[str, str]) -> StockResult:
        code, name = code_name
        param_grid = [
            {"rsi_low": 30, "rsi_high": 70, "vol_spike_min": 1.3, "min_score": 2},
            {"rsi_low": 35, "rsi_high": 65, "vol_spike_min": 1.5, "min_score": 2},
            {"rsi_low": 25, "rsi_high": 75, "vol_spike_min": 1.2, "min_score": 2},
        ]
        results = optimize_params(code, name, param_grid)
        valid = [r for r in results if r.error is None]
        if not valid:
            return StockResult(code=code, name=name, params=StrategyParams(), error="전체실패")
        best = max(valid, key=lambda x: x.total_return_pct)
        return best

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_process, c): c for c in candidates}
        for future in as_completed(futures):
            try:
                res = future.result(timeout=120)
                best_results.append(res)
            except Exception as e:
                c = futures[future]
                best_results.append(
                    StockResult(code=c[0], name=c[1], params=StrategyParams(), error=str(e)[:120])
                )

    best_results.sort(key=lambda x: x.total_return_pct, reverse=True)
    return best_results


def print_report(results: List[StockResult], top_n: int = 10) -> None:
    print(f"\n{'='*80}")
    print(f"종목별 최적 전략 결과 (상위 {top_n})")
    print(f"{'='*80}")
    print(
        f"{'순위':>4} {'종목':10} {'거래수':>6} {'승률':>8} {'수익률':>10} {'평균이익':>10} {'평균손실':>10} {'MDD':>8}"
    )
    print("-" * 80)
    for idx, r in enumerate(results[:top_n], 1):
        print(
            f"{idx:>4} {r.name:10} {r.trades:>6} {r.win_rate:>7.1f}% {r.total_return_pct:>9.1f}% "
            f"{r.avg_win:>9.1f}% {r.avg_loss:>8.1f}% {r.max_drawdown:>7.1f}%"
        )
    print(f"{'='*80}\n")


if __name__ == "__main__":
    import sys

    max_stocks = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    results = scan_market(max_workers=workers, max_stocks=max_stocks)
    print_report(results, top_n=min(10, len(results)))
