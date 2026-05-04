-- V4: Create ticker_recommendations table
-- Stores the final per-ticker recommendation produced by the DecisionMakerAgent.
-- Each row is the actionable output shown to the user in the frontend dashboard.

CREATE TABLE ticker_recommendations (
    id                UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id        UUID         NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    symbol            VARCHAR(20)  NOT NULL,
    recommendation    VARCHAR(10)  NOT NULL CHECK (recommendation IN ('BUY', 'SELL', 'HOLD')),
    confidence_score  NUMERIC(5,2) NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 100),
    rationale         TEXT         NOT NULL,
    current_price     VARCHAR(20),
    target_price      VARCHAR(20),
    risk_level        VARCHAR(10)  CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
    created_at        TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_recommendations_session_id ON ticker_recommendations(session_id);
CREATE INDEX idx_recommendations_symbol     ON ticker_recommendations(symbol);

COMMENT ON TABLE  ticker_recommendations                   IS 'Final per-ticker BUY/SELL/HOLD decision from the DecisionMakerAgent';
COMMENT ON COLUMN ticker_recommendations.recommendation    IS 'Final recommendation: BUY, SELL, or HOLD';
COMMENT ON COLUMN ticker_recommendations.confidence_score  IS 'Confidence percentage 0–100 from the Decision Maker';
COMMENT ON COLUMN ticker_recommendations.rationale         IS 'Human-readable explanation for the recommendation';
COMMENT ON COLUMN ticker_recommendations.current_price     IS 'Approximate current price string fetched by the agent (e.g. $189.50)';
COMMENT ON COLUMN ticker_recommendations.target_price      IS 'Agent-suggested target price string (e.g. $210.00)';
COMMENT ON COLUMN ticker_recommendations.risk_level        IS 'Risk classification: LOW, MEDIUM, or HIGH';

