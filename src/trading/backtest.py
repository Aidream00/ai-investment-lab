"""
간단한 백테스트 엔진
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.trading.virtual_portfolio import Portfolio


@dataclass
class PriceData:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass
class BacktestResult:
    start_date: str
    end_date: str
    initial_capital: float
    final_value: float
    total_return: float
    total_return_pct: float
    num_trades: int
    win_rate: float
    avg_win: float
    avg_loss: float
    max_drawdown: float
    sharpe_ratio: float


class Backtester:
    def __init__(self, initial_capital: float = 10_000_000):
        self.initial_capital = initial_capital
        self.portfolio = Portfolio(initial_capital=initial_capital)

    def run(
        self,
        price_data: List[PriceData],
        strategy_func,
        symbol: str = "target",
    ) -> BacktestResult:
        price_by_date = {p.date: p for p in price_data}
        dates = sorted(price_by_date.keys())

        equity_curve: List[float] = []
        max_equity = self.initial_capital

        for idx, date in enumerate(dates):
            price = price_by_date[date]
            self.portfolio.update_price(symbol, price.close)
            strategy_func(idx, price_data, self.portfolio)
            equity = self.portfolio.total_value
            equity_curve.append(equity)
            max_equity = max(max_equity, equity)

        trades = self.portfolio.trade_history
        wins = [t for t in trades if t.pnl and t.pnl > 0]
        losses = [t for t in trades if t.pnl and t.pnl < 0]
        win_rate = len(wins) / len(trades) * 100 if trades else 0.0
        avg_win = sum(t.pnl for t in wins) / len(wins) if wins else 0.0
        avg_loss = sum(abs(t.pnl) for t in losses) / len(losses) if losses else 0.0

        peak = max_equity
        max_dd = 0.0
        for eq in equity_curve:
            if peak > 0:
                dd = (peak - eq) / peak * 100
                max_dd = max(max_dd, dd)

        final_value = self.portfolio.total_value
        total_return = final_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        sharpe = 0.0
        if len(equity_curve) > 1:
            import statistics
            returns = []
            for i in range(1, len(equity_curve)):
                if equity_curve[i - 1] > 0:
                    returns.append((equity_curve[i] - equity_curve[i - 1]) / equity_curve[i - 1])
            if returns:
                mean_r = statistics.mean(returns)
                std_r = statistics.stdev(returns) if len(returns) > 1 else 0
                sharpe = (mean_r / std_r * (252 ** 0.5)) if std_r > 0 else 0.0

        return BacktestResult(
            start_date=dates[0] if dates else "",
            end_date=dates[-1] if dates else "",
            initial_capital=self.initial_capital,
            final_value=round(final_value, 2),
            total_return=round(total_return, 2),
            total_return_pct=round(total_return_pct, 2),
            num_trades=len(trades),
            win_rate=round(win_rate, 2),
            avg_win=round(avg_win, 2),
            avg_loss=round(avg_loss, 2),
            max_drawdown=round(max_dd, 2),
            sharpe_ratio=round(sharpe, 2),
        )
