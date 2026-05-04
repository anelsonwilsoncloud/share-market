-- V1: Create analysis_sessions table
-- Stores the top-level analysis session created when a user submits
-- their tickers + BUY/SELL action. Each session is identified by a UUID.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE analysis_sessions (
    id              UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    action          VARCHAR(4)   NOT NULL CHECK (action IN ('BUY', 'SELL')),
    status          VARCHAR(20)  NOT NULL DEFAULT 'PENDING'
                                 CHECK (status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')),
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    completed_at    TIMESTAMPTZ,
    error_message   TEXT
);

CREATE INDEX idx_sessions_status     ON analysis_sessions(status);
CREATE INDEX idx_sessions_created_at ON analysis_sessions(created_at DESC);

COMMENT ON TABLE  analysis_sessions               IS 'Top-level record for each user analysis request';
COMMENT ON COLUMN analysis_sessions.action         IS 'BUY or SELL — the intent the user wants analysed';
COMMENT ON COLUMN analysis_sessions.status         IS 'Lifecycle: PENDING → PROCESSING → COMPLETED | FAILED';
COMMENT ON COLUMN analysis_sessions.error_message  IS 'Populated only when status = FAILED';

