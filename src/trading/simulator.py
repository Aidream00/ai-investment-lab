"""가상 매매 시뮬레이터 (리포트/시나리오 분석 전용)

- committee_decide()는 "매매 신호"가 아니라
  사용자 제공 조건을 기반으로 분석 리포트를 생성하는 용도로만 사용
- buy/sell/hold와 같은 투자 판단 로직은 포함하지 않음
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.analysis.llm_client import generate as llm_generate
from src.memory.memory import init_db, save_trade, save_memory, get_memories
from src.trading.virtual_portfolio import Portfolio, Trade
from src.trading.backtest import PriceData


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class BacktestResult:
    start_date: str = ""
    end_date: str = ""
    initial_capital: float = 0.0
    final_value: float = 0.0
    total_return: float = 0.0
    total_return_pct: float = 0.0
    num_trades: int = 0
    win_rate: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    max_drawdown: float = 0.0
    sharpe_ratio: float = 0.0


class InvestmentCommittee:
    """분석 조건/상황을 받아 리포트를 요약해주는 역할"""

    def __init__(self, model: str = "qwen3:8b", decision_interval: int = 3):
        self.model = model
        self.decision_interval = max(1, decision_interval)
        self._cache: Dict[str, Dict[str, Any]] = {}

    def _key(self, analysis: Dict[str, Any]) -> str:
        return f"""{analysis.get("code") or analysis.get("stock") or ""}:{hash(analysis.get("raw") or "")}:{self.decision_interval}"""

    def decide(self, analysis: Dict[str, Any], day_index: int = 0) -> Dict[str, Any]:
        cache_key = self._key(analysis)
        if cache_key in self._cache:
            cached = self._cache[cache_key]
            if day_index % self.decision_interval == 0:
                return cached
        prompt = f"""당신은 AI 투자 분석 리포터입니다. 아래 분석 조건을 바탕으로 구조화된 리포트를 작성하세요.

분석 데이터:
{json.dumps(analysis, ensure_ascii=False, indent=2)[:3000]}

요청 형식:
- condition: 적용된 조건 요약
- analysis: 해당 조건 중심 분석
- basis: 근거/기준

JSON으로 답변:
{{"condition":"...","analysis":"...","basis":"..."}}"""
        text = llm_generate(prompt, temperature=0.2, max_tokens=320, context_length=3072, use_gpu=False)
        decision: Dict[str, Any] = {"condition": "", "analysis": text[:220], "basis": ""}
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                decision = json.loads(text[start:end])
        except Exception:
            pass
        self._cache[cache_key] = decision
        return decision


class VirtualTrader:
    def __init__(self, initial_capital: float = 10_000_000.0):
        self.portfolio = Portfolio(initial_capital=initial_capital)
        self.committee = InvestmentCommittee()
        self.simulation_days = 0
        self.daily_returns: List[float] = []

    def execute_day(self, stock_code: str, stock_name: str, price: float, analysis: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        report = None
        if analysis:
            report = self.committee.decide(analysis)
        self.portfolio.update_price(stock_code, price)
        self.simulation_days += 1
        daily_ret = self.portfolio.total_pnl_pct
        self.daily_returns.append(daily_ret)
        return report

    def simulate(self, price_data: List[PriceData], stock_code: str, stock_name: str, analysis: Dict[str, Any]) -> BacktestResult:
        self.portfolio = Portfolio(initial_capital=self.portfolio.initial_capital)
        self.daily_returns = []
        self.simulation_days = 0

        for price in price_data:
            self.execute_day(stock_code, stock_name, price.close, analysis)
            self.portfolio.update_price(stock_code, price.close)

        trades = self.portfolio.trade_history
        wins = [t for t in trades if t.pnl and t.pnl > 0]
        losses = [t for t in trades if t.pnl and t.pnl < 0]
        win_rate = len(wins) / len(trades) * 100 if trades else 0.0
        avg_win = sum(t.pnl for t in wins) / len(wins) if wins else 0.0
        avg_loss = sum(abs(t.pnl) for t in losses) / len(losses) if losses else 0.0
        final_value = self.portfolio.total_value
        total_return_pct = ((final_value - self.portfolio.initial_capital) / self.portfolio.initial_capital) * 100

        return BacktestResult(
            start_date=price_data[0].date if price_data else "",
            end_date=price_data[-1].date if price_data else "",
            initial_capital=self.portfolio.initial_capital,
            final_value=round(final_value, 2),
            total_return=round(final_value - self.portfolio.initial_capital, 2),
            total_return_pct=round(total_return_pct, 2),
            num_trades=len(trades),
            win_rate=round(win_rate, 2),
            avg_win=round(avg_win, 2),
            avg_loss=round(avg_loss, 2),
            max_drawdown=0.0,
            sharpe_ratio=0.0,
        )

    def get_performance_summary(self) -> Dict[str, Any]:
        trades = self.portfolio.trade_history
        wins = [t for t in trades if t.pnl and t.pnl > 0]
        losses = [t for t in trades if t.pnl and t.pnl < 0]

        return {
            "시뮬레이션_일수": self.simulation_days,
            "초기자본": self.portfolio.initial_capital,
            "현재자산": round(self.portfolio.total_value, 2),
            "평가손익": round(self.portfolio.total_pnl, 2),
            "수익률": round(self.portfolio.total_pnl_pct, 2),
            "보유종목수": self.portfolio.num_positions,
            "총거래수": len(trades),
            "승률": round(len(wins) / len(trades) * 100, 2) if trades else 0.0,
            "평균수익": round(sum(t.pnl for t in wins) / len(wins), 2) if wins else 0.0,
            "평균손실": round(sum(t.pnl for t in losses) / len(losses), 2) if losses else 0.0,
        }
