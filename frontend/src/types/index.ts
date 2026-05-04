// ── Domain types shared across the frontend ──────────────────────────────────

export type Action = 'BUY' | 'SELL';
export type SessionStatus = 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'FAILED';
export type Recommendation = 'BUY' | 'SELL' | 'HOLD';
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';

// ── API DTOs ─────────────────────────────────────────────────────────────────

export interface AnalysisRequestPayload {
  tickers: string[];
  action: Action;
}

export interface AnalysisSubmitResponse {
  sessionId: string;
  status: SessionStatus;
  message: string;
}

export interface TickerRecommendation {
  symbol: string;
  recommendation: Recommendation;
  confidenceScore: number;
  rationale: string;
  currentPrice?: string;
  targetPrice?: string;
  riskLevel?: RiskLevel;
}

export interface SessionStatusResponse {
  sessionId: string;
  status: SessionStatus;
  action: Action;
  createdAt: string;
  completedAt?: string;
  errorMessage?: string;
  recommendations: TickerRecommendation[];
}

export interface AgentReport {
  agentName: string;
  rawOutput: string;
  createdAt: string;
}

// ── Form types ────────────────────────────────────────────────────────────────

export interface AnalysisFormValues {
  tickers: { symbol: string }[];
  action: Action;
}

