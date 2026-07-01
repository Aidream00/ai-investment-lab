-- ============================================================
-- AI Investment Lab - invest_db 스키마
-- Phase 2 기억 시스템 기반
-- ============================================================

-- 1. 분석 기록
CREATE TABLE IF NOT EXISTS analyses (
    id              SERIAL PRIMARY KEY,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    stock_code      VARCHAR(20) NOT NULL,
    stock_name      VARCHAR(100) NOT NULL,
    analysis_type   VARCHAR(50),
    data_json       JSONB,
    summary         TEXT,
    recommendation  TEXT,
    target_price    NUMERIC(12,2),
    stop_loss       NUMERIC(12,2),
    context         TEXT
);
CREATE INDEX IF NOT EXISTS idx_analyses_stock_code ON analyses(stock_code);
CREATE INDEX IF NOT EXISTS idx_analyses_created_at  ON analyses(created_at);

-- 2. 거래 기록
CREATE TABLE IF NOT EXISTS trades (
    id              SERIAL PRIMARY KEY,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    stock_code      VARCHAR(20) NOT NULL,
    stock_name      VARCHAR(100),
    action          VARCHAR(10) NOT NULL,          -- buy / sell
    price           NUMERIC(12,2),
    quantity        INTEGER,
    fee             NUMERIC(12,2) DEFAULT 0,
    reason          TEXT,
    result_json     JSONB,
    pnl             NUMERIC(12,2),
    pnl_pct         NUMERIC(8,4),
    session_id      VARCHAR(100)                   -- 시뮬레이션 세션
);
CREATE INDEX IF NOT EXISTS idx_trades_stock_code ON trades(stock_code);
CREATE INDEX IF NOT EXISTS idx_trades_created_at  ON trades(created_at);

-- 3. 투자 기억 / 교훈
CREATE TABLE IF NOT EXISTS memory (
    id              SERIAL PRIMARY KEY,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    category        VARCHAR(50) NOT NULL,        -- success / failure / pattern / lesson
    stock_code      VARCHAR(20),
    stock_name      VARCHAR(100),
    title           VARCHAR(255),
    content         TEXT,
    tags            TEXT[],                      -- PostgreSQL 배열
    importance      INTEGER DEFAULT 1,
    source_type     VARCHAR(50),                -- 뉴스/공시/재무/차트/위원회
    related_trade_id INTEGER                     -- trades.id 참조
);
CREATE INDEX IF NOT EXISTS idx_memory_category   ON memory(category);
CREATE INDEX IF NOT EXISTS idx_memory_stock_code ON memory(stock_code);
CREATE INDEX IF NOT EXISTS idx_memory_tags       ON memory USING GIN(tags);

-- 4. 뉴스 분석 결과
CREATE TABLE IF NOT EXISTS news_analysis (
    id              SERIAL PRIMARY KEY,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source          VARCHAR(200),
    title           VARCHAR(500),
    url             TEXT,
    sentiment       VARCHAR(20),                 -- 긍정/부정/중립
    impact          VARCHAR(10),                 -- 상/중/하
    summary         TEXT,
    related_stocks  TEXT[],
    analysis_json   JSONB
);
CREATE INDEX IF NOT EXISTS idx_news_created_at ON news_analysis(created_at);
CREATE INDEX IF NOT EXISTS idx_news_sentiment  ON news_analysis(sentiment);

-- 5. 공시 분석 결과
CREATE TABLE IF NOT EXISTS dart_analysis (
    id              SERIAL PRIMARY KEY,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    corp_code       VARCHAR(20),
    stock_code      VARCHAR(20),
    rcept_no        VARCHAR(50) UNIQUE,
    report_nm       TEXT,
    importance      VARCHAR(10),                 -- 대/중/소
    sentiment       VARCHAR(20),
    key_points      TEXT[],
    impact_analysis TEXT,
    analysis_json   JSONB
);
CREATE INDEX IF NOT EXISTS idx_dart_stock_code ON dart_analysis(stock_code);
CREATE INDEX IF NOT EXISTS idx_dart_importance ON dart_analysis(importance);
