"""소규모 종목 빠른 백테스트 검증 스크립트"""
from __future__ import annotations

from src.trading.strategy_scanner import _run_backtest, StrategyParams
from src.pipeline.price_collector import fetch_kr_stock


def main() -> None:
    candidates = [
        ("005930", "삼성전자"),
        ("000660", "SK하이닉스"),
    ]

    param_grid = [
        {"rsi_low": 30, "rsi_high": 70, "vol_spike_min": 1.2, "min_score": 2},
        {"rsi_low": 35, "rsi_high": 65, "vol_spike_min": 1.5, "min_score": 2},
        {"rsi_low": 25, "rsi_high": 75, "vol_spike_min": 1.1, "min_score": 2},
    ]

    print("=" * 72)
    print("소규모 백테스트 검증 (삼성전자/SK하이닉스)")
    print("=" * 72)

    for code, name in candidates:
        rows = fetch_kr_stock(code, years=1)
        print(f"\n[{name}] 조회 데이터={len(rows)}건")
        if not rows:
            print("  -> 데이터 없음")
            continue

        for p in param_grid:
            params = StrategyParams(**p)
            result = _run_backtest(code, name, params)
            print(
                f"  RSI {p['rsi_low']}/{p['rsi_high']}, VOL>{p['vol_spike_min']}, "
                f"score>={p['min_score']} => trades={result.trades}, "
                f"ret={result.total_return_pct:.2f}%, wr={result.win_rate:.1f}%"
            )


if __name__ == "__main__":
    main()
