import axios from 'axios';
import type {
  AgentReport,
  AnalysisRequestPayload,
  AnalysisSubmitResponse,
  SessionStatusResponse,
} from '../types';

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

/** Submit tickers + BUY/SELL action. Returns session_id immediately. */
export async function submitAnalysis(
  payload: AnalysisRequestPayload
): Promise<AnalysisSubmitResponse> {
  const { data } = await api.post<AnalysisSubmitResponse>('/analysis', payload);
  return data;
}

/** Poll session status — call repeatedly until status is COMPLETED or FAILED. */
export async function getSessionStatus(
  sessionId: string
): Promise<SessionStatusResponse> {
  const { data } = await api.get<SessionStatusResponse>(`/sessions/${sessionId}/status`);
  return data;
}

/** Fetch raw per-agent reports for a completed session. */
export async function getAgentReports(sessionId: string): Promise<AgentReport[]> {
  const { data } = await api.get<AgentReport[]>(`/sessions/${sessionId}/reports`);
  return data;
}

