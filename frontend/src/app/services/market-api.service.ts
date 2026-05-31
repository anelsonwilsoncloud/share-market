import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  AgentReport,
  AnalysisRequestPayload,
  AnalysisSubmitResponse,
  SessionStatusResponse,
} from '../models';

@Injectable({ providedIn: 'root' })
export class MarketApiService {
  private readonly baseUrl = '/api/v1';

  constructor(private http: HttpClient) {}

  /** Submit tickers + BUY/SELL action. Returns session_id immediately. */
  submitAnalysis(payload: AnalysisRequestPayload): Observable<AnalysisSubmitResponse> {
    return this.http.post<AnalysisSubmitResponse>(`${this.baseUrl}/analysis`, payload);
  }

  /** Poll session status — call repeatedly until status is COMPLETED or FAILED. */
  getSessionStatus(sessionId: string): Observable<SessionStatusResponse> {
    return this.http.get<SessionStatusResponse>(`${this.baseUrl}/sessions/${sessionId}/status`);
  }

  /** Fetch raw per-agent reports for a completed session. */
  getAgentReports(sessionId: string): Observable<AgentReport[]> {
    return this.http.get<AgentReport[]>(`${this.baseUrl}/sessions/${sessionId}/reports`);
  }
}

