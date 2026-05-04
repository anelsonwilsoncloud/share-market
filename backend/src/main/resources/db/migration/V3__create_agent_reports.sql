-- V3: Create agent_reports table
-- Stores the raw text output from each CrewAI agent for a session.
-- There will be one row per agent per session
-- (MarketResearchAgent, TechnicalAnalysisAgent, FundamentalAnalysisAgent, DecisionMakerAgent).

CREATE TABLE agent_reports (
    id          UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  UUID         NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    agent_name  VARCHAR(100) NOT NULL,
    raw_output  TEXT         NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_reports_session_id ON agent_reports(session_id);

COMMENT ON TABLE  agent_reports             IS 'Raw output from each CrewAI agent per analysis session';
COMMENT ON COLUMN agent_reports.agent_name  IS 'Name of the CrewAI agent, e.g. MarketResearchAgent';
COMMENT ON COLUMN agent_reports.raw_output  IS 'Full markdown/text output produced by the agent';

