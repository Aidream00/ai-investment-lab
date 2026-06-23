"""
가상 포트폴리오 관리
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class Position:
    stock_code: str
    stock_name: str
    quantity: int
    buy_price: float
    buy_date: str
    current_price: float = 0.0

    @property
    def value(self) -> float:
        return self.quantity * self.current_price

    @property
    def cost(self) -> float:
        return self.quantity * self.buy_price

    @property
    def pnl(self) -> float:
        return self.value - self.cost

    @property
    def pnl_pct(self) -> float:
        if self.cost == 0:
            return 0.0
        return (self.pnl / self.cost) * 100


@dataclass
class Trade:
    date: str
    stock_code: str
    stock_name: str
    action: str  # buy / sell
    price: float
    quantity: int
    reason: str
    fee: float = 0.0
    pnl: Optional[float] = None
    pnl_pct: Optional[float] = None


@dataclass
class Portfolio:
    initial_capital: float = 10_000_000.0
    cash: float = field(init=False)
    positions: Dict[str, Position] = field(default_factory=dict)
    trade_history: List[Trade] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self) -> None:
        self.cash = self.initial_capital

    @property
    def total_value(self) -> float:
        return self.cash + sum(p.value for p in self.positions.values())

    @property
    def total_pnl(self) -> float:
        return self.total_value - self.initial_capital

    @property
    def total_pnl_pct(self) -> float:
        return (self.total_pnl / self.initial_capital) * 100

    @property
    def num_positions(self) -> int:
        return len(self.positions)

    def buy(self, stock_code: str, stock_name: str, price: float, quantity: int, reason: str = "") -> Optional[Trade]:
        cost = price * quantity
        fee = cost * 0.00015  # 약 0.015% 수수료 + 세금 (실제보다 약간 높게)
        total = cost + fee
        if total > self.cash:
            return None
        self.cash -= total
        if stock_code in self.positions:
            pos = self.positions[stock_code]
            pos.quantity += quantity
            pos.buy_price = (pos.buy_price * (pos.quantity - quantity) + cost) / pos.quantity
        else:
            self.positions[stock_code] = Position(
                stock_code=stock_code,
                stock_name=stock_name,
                quantity=quantity,
                buy_price=price,
                buy_date=datetime.now().isoformat(),
                current_price=price,
            )
        trade = Trade(
            date=datetime.now().isoformat(),
            stock_code=stock_code,
            stock_name=stock_name,
            action="buy",
            price=price,
            quantity=quantity,
            reason=reason,
            fee=fee,
        )
        self.trade_history.append(trade)
        return trade

    def sell(self, stock_code: str, price: float, reason: str = "") -> Optional[Trade]:
        if stock_code not in self.positions:
            return None
        pos = self.positions[stock_code]
        revenue = price * pos.quantity
        fee = revenue * 0.00015
        net = revenue - fee
        pnl = net - pos.cost
        pnl_pct = (pnl / pos.cost * 100) if pos.cost else 0.0
        self.cash += net
        trade = Trade(
            date=datetime.now().isoformat(),
            stock_code=stock_code,
            stock_name=pos.stock_name,
            action="sell",
            price=price,
            quantity=pos.quantity,
            reason=reason,
            fee=fee,
            pnl=pnl,
            pnl_pct=pnl_pct,
        )
        self.trade_history.append(trade)
        del self.positions[stock_code]
        return trade

    def update_price(self, stock_code: str, price: float) -> None:
        if stock_code in self.positions:
            self.positions[stock_code].current_price = price

    def summary(self) -> str:
        lines = [
            f"초기자본: {self.initial_capital:,.0f}원",
            f"현재자산: {self.total_value:,.0f}원",
            f"현금: {self.cash:,.0f}원",
            f"평가손익: {self.total_pnl:,.0f}원 ({self.total_pnl_pct:+.2f}%)",
            f"보유종목수: {self.num_positions}",
        ]
        for pos in self.positions.values():
            lines.append(
                f"  {pos.stock_name}({pos.stock_code}): "
                f"{pos.quantity}주 @ {pos.buy_price:,.0f} "
                f"(현재 {pos.current_price:,.0f}, {pos.pnl_pct:+.2f}%)"
            )
        return "\n".join(lines)
