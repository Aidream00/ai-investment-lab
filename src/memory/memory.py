"""
SQLite 기반 투자 기억 시스템
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "processed" / "memory.db"


def get_connection() -> sqlite3.Connection:
    """DB 연결 반환"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """테이블 생성"""
    conn = get_connection()
    cur = conn.cursor()

    # 분석 기록
    cur.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            stock_code TEXT,
            stock_name TEXT,
            analysis_type TEXT,
            data_json TEXT,
            summary TEXT,
            recommendation TEXT,
            target_price REAL,
            stop_loss REAL
        )
    """)

    # 거래 기록
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            stock_code TEXT,
            stock_name TEXT,
            action TEXT,  -- buy / sell
            price REAL,
            quantity INTEGER,
            reason TEXT,
            result_json TEXT,
            pnl REAL,
            pnl_pct REAL
        )
    """)

    # 투자 기억 (교훈/패턴)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            category TEXT,  -- success / failure / pattern / lesson
            stock_code TEXT,
            stock_name TEXT,
            title TEXT,
            content TEXT,
            tags TEXT,  -- JSON 배열
            importance INTEGER DEFAULT 1
        )
    """)

    conn.commit()
    conn.close()


def save_analysis(
    stock_code: str,
    stock_name: str,
    analysis_type: str,
    data: Dict[str, Any],
    summary: str = "",
    recommendation: str = "",
    target_price: Optional[float] = None,
    stop_loss: Optional[float] = None,
) -> int:
    """분석 결과 저장"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO analyses
        (created_at, stock_code, stock_name, analysis_type, data_json, summary, recommendation, target_price, stop_loss)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        stock_code,
        stock_name,
        analysis_type,
        json.dumps(data, ensure_ascii=False),
        summary,
        recommendation,
        target_price,
        stop_loss,
    ))
    conn.commit()
    analysis_id = cur.lastrowid or 0
    conn.close()
    return analysis_id


def save_trade(
    stock_code: str,
    stock_name: str,
    action: str,
    price: float,
    quantity: int,
    reason: str,
    result: Optional[Dict] = None,
    pnl: Optional[float] = None,
    pnl_pct: Optional[float] = None,
) -> int:
    """거래 기록 저장"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO trades
        (created_at, stock_code, stock_name, action, price, quantity, reason, result_json, pnl, pnl_pct)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        stock_code,
        stock_name,
        action,
        price,
        quantity,
        reason,
        json.dumps(result, ensure_ascii=False) if result else None,
        pnl,
        pnl_pct,
    ))
    conn.commit()
    trade_id = cur.lastrowid or 0
    conn.close()
    return trade_id


def save_memory(
    category: str,
    title: str,
    content: str,
    stock_code: Optional[str] = None,
    stock_name: Optional[str] = None,
    tags: Optional[List[str]] = None,
    importance: int = 1,
) -> int:
    """투자 기억 저장 (성공/실패 교훈)"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO memory
        (created_at, category, stock_code, stock_name, title, content, tags, importance)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        category,
        stock_code,
        stock_name,
        title,
        content,
        json.dumps(tags or [], ensure_ascii=False),
        importance,
    ))
    conn.commit()
    memory_id = cur.lastrowid or 0
    conn.close()
    return memory_id


def get_recent_analyses(stock_code: Optional[str] = None, limit: int = 10) -> List[Dict]:
    """최근 분석 기록 조회"""
    conn = get_connection()
    cur = conn.cursor()
    if stock_code:
        cur.execute("SELECT * FROM analyses WHERE stock_code = ? ORDER BY created_at DESC LIMIT ?", (stock_code, limit))
    else:
        cur.execute("SELECT * FROM analyses ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_recent_trades(limit: int = 20) -> List[Dict]:
    """최근 거래 기록 조회"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM trades ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_memories(category: Optional[str] = None, limit: int = 20) -> List[Dict]:
    """투자 기억 조회"""
    conn = get_connection()
    cur = conn.cursor()
    if category:
        cur.execute("SELECT * FROM memory WHERE category = ? ORDER BY importance DESC, created_at DESC LIMIT ?", (category, limit))
    else:
        cur.execute("SELECT * FROM memory ORDER BY importance DESC, created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


if __name__ == "__main__":
    init_db()
    print("DB 초기화 완료")
    test_id = save_analysis("005930", "삼성전자", "재무", {"per": 15, "pbr": 1.2}, "PER 15배 PBR 1.2배", "buy", 70000, 60000)
    print(f"분석 저장 ID: {test_id}")
    for row in get_recent_analyses():
        print(row["stock_name"], row["recommendation"], row["created_at"])
