-- V2: Create tickers table
-- Stores the individual stock ticker symbols submitted in each session.
-- One session can have 5 or more tickers (enforced at the application layer).

CREATE TABLE tickers (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  UUID        NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    symbol      VARCHAR(20) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tickers_session_id ON tickers(session_id);

COMMENT ON TABLE  tickers            IS 'Stock ticker symbols submitted as part of an analysis session';
COMMENT ON COLUMN tickers.symbol     IS 'Stock ticker symbol, e.g. AAPL, TSLA, GOOGL';
COMMENT ON COLUMN tickers.session_id IS 'Foreign key back to the parent analysis_sessions row';

