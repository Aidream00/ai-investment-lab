"""
Basic quantitative stock screener for KRX market.
Uses FinanceDataReader for free market data.
"""
from __future__ import annotations

import datetime
import json
from typing import Any

import pandas as pd

try:
    import FinanceDataReader as fdr
except Exception:  # pragma: no cover
    fdr = None  # type: ignore[assignment]


class BaseScreener:
    def run(self) -> pd.DataFrame:
        raise NotImplementedError


class VolumeSpikeScreener(BaseScreener):
    """거래량 급증 종목 스크리너"""

    def __init__(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        top_n: int = 20,
    ) -> None:
        self.start_date = start_date or (
            datetime.date.today() - datetime.timedelta(days=30)
        ).isoformat()
        self.end_date = end_date or datetime.date.today().isoformat()
        self.top_n = top_n

    def run(self) -> pd.DataFrame:
        if fdr is None:
            raise RuntimeError("FinanceDataReader가 필요합니다. pip install finance-datareader")

        # KRX 전체 종목 리스트
        krx = fdr.StockListing("KOSPI")
        results = []

        for _, row in krx.head(50).iterrows():
            code = row["Code"]
            try:
                df = fdr.DataReader(code, self.start_date, self.end_date)
                if df is None or df.empty or len(df) < 20:
                    continue

                df["VolumeChange"] = df["Volume"].pct_change()
                latest = df.iloc[-1]
                prev_avg = df["Volume"].iloc[-11:-1].mean()
                spike_ratio = latest["Volume"] / prev_avg if prev_avg > 0 else 0
                results.append(
                    {
                        "종목코드": code,
                        "종목명": row["Name"],
                        "현재가": latest["Close"],
                        "거래량": latest["Volume"],
                        "평균대비": round(spike_ratio, 2),
                        "등락률": round((latest["Close"] - df["Close"].iloc[-2]) / df["Close"].iloc[-2] * 100, 2),
                    }
                )
            except Exception:
                continue

        result_df = pd.DataFrame(results)
        if result_df.empty:
            return result_df

        return result_df.sort_values("평균대비", ascending=False).head(self.top_n)


class RSIScreener(BaseScreener):
    """RSI 과매도/과매수 스크리너"""

    def __init__(self, start_date: str | None = None, end_date: str | None = None, period: int = 14, oversold: int = 30, overbought: int = 70, top_n: int = 20) -> None:
        self.start_date = start_date or (datetime.date.today() - datetime.timedelta(days=120)).isoformat()
        self.end_date = end_date or datetime.date.today().isoformat()
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        self.top_n = top_n

    def _compute_rsi(self, series: pd.Series) -> pd.Series:
        delta = series.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        avg_gain = gain.rolling(self.period).mean()
        avg_loss = loss.rolling(self.period).mean()
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def run(self) -> pd.DataFrame:
        if fdr is None:
            raise RuntimeError("FinanceDataReader가 필요합니다.")

        krx = fdr.StockListing("KOSPI")
        results = []

        for _, row in krx.head(50).iterrows():
            code = row["Code"]
            try:
                df = fdr.DataReader(code, self.start_date, self.end_date)
                if df.empty or len(df) < self.period + 10:
                    continue

                df["RSI"] = self._compute_rsi(df["Close"])
                latest_rsi = df["RSI"].iloc[-1]
                latest = df.iloc[-1]

                if pd.isna(latest_rsi):
                    continue

                signal = "과매도" if latest_rsi < self.oversold else "과매수" if latest_rsi > self.overbought else "중립"
                results.append(
                    {
                        "종목코드": code,
                        "종목명": row["Name"],
                        "현재가": latest["Close"],
                        "RSI": round(latest_rsi, 2),
                        "신호": signal,
                    }
                )
            except Exception:
                continue

        result_df = pd.DataFrame(results)
        if result_df.empty:
            return result_df

        # 극단값 우선
        result_df["우선순위"] = result_df["신호"].map({"과매도": 0, "과매수": 1, "중립": 2})
        return result_df.sort_values(["우선순위", "RSI"]).head(self.top_n)


def generate_report(screener_name: str, df: pd.DataFrame) -> str:
    today = datetime.date.today().isoformat()
    lines = [
        f"# {screener_name} 결과 — {today}",
        "",
        f"- 검색 종목 수: {len(df)}",
        f"- 기준일: {today}",
        "",
        "| 종목명 | 종목코드 | 현재가 | 거래량 | 평균대비 | 등락률 |",
        "|--------|----------|--------|--------|----------|--------|",
    ]

    if screener_name == "거래량 급증 스크리너":
        for _, r in df.iterrows():
            lines.append(f"| {r['종목명']} | {r['종목코드']} | {r['현재가']} | {r['거래량']} | {r['평균대비']} | {r['등락률']}% |")
    elif screener_name == "RSI 스크리너":
        lines = [
            f"# {screener_name} 결과 — {today}",
            "",
            f"- 검색 종목 수: {len(df)}",
            f"- 기준일: {today}",
            "",
            "| 종목명 | 종목코드 | 현재가 | RSI | 신호 |",
            "|--------|----------|--------|-----|------|",
        ]
        for _, r in df.iterrows():
            lines.append(f"| {r['종목명']} | {r['종목코드']} | {r['현재가']} | {r['RSI']} | {r['신호']} |")

    lines += [
        "",
        "## 면책 조항",
        "",
        "본 분석은 자동화된 퀀트 스크리너 결과이며, 투자 판단의 최종 책임은 투자자 본인에게 있습니다.",
    ]

    return "\n".join(lines)


def save_report(screener_name: str, df: pd.DataFrame, path: str) -> str:
    report = generate_report(screener_name, df)
    with open(path, "w", encoding="utf-8") as f:
        f.write(report)
    return path


if __name__ == "__main__":
    # 거래량 급증 스크리너 실행 예시
    screener = VolumeSpikeScreener()
    try:
        result = screener.run()
        print(result.head())
        save_report("거래량 급증 스크리너", result, "data/volume_spike_report.md")
    except Exception as e:
        print(f"Error: {e}")
