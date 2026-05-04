import { useState, useEffect } from 'react';
import { CheckCircle, XCircle, Clock, Loader2, ChevronDown, ChevronUp } from 'lucide-react';
import { RecommendationCard } from './RecommendationCard';
import { AgentReportCard } from './AgentReportCard';
import { getAgentReports } from '../api/marketApi';
import type { AgentReport, SessionStatusResponse } from '../types';

interface Props {
  session: SessionStatusResponse;
}

export function ResultsDashboard({ session }: Props) {
  const [agentReports, setAgentReports] = useState<AgentReport[]>([]);
  const [showReports, setShowReports] = useState(false);
  const [loadingReports, setLoadingReports] = useState(false);

  const isCompleted = session.status === 'COMPLETED';
  const isFailed    = session.status === 'FAILED';
  const isRunning   = session.status === 'PENDING' || session.status === 'PROCESSING';

  useEffect(() => {
    if (isCompleted && showReports && agentReports.length === 0) {
      setLoadingReports(true);
      getAgentReports(session.sessionId)
        .then(setAgentReports)
        .catch(console.error)
        .finally(() => setLoadingReports(false));
    }
  }, [isCompleted, showReports, session.sessionId, agentReports.length]);

  return (
    <div className="space-y-6">
      {/* ── Status Banner ─────────────────────────────────── */}
      <div
        className={`flex items-center gap-3 rounded-xl px-5 py-4 ${
          isCompleted ? 'bg-green-50 border border-green-200' :
          isFailed    ? 'bg-red-50 border border-red-200' :
                        'bg-blue-50 border border-blue-200'
        }`}
      >
        {isCompleted && <CheckCircle className="w-5 h-5 text-green-600 shrink-0" />}
        {isFailed    && <XCircle     className="w-5 h-5 text-red-600 shrink-0" />}
        {isRunning   && <Loader2     className="w-5 h-5 text-blue-600 shrink-0 animate-spin" />}

        <div className="flex-1">
          <p className={`font-semibold ${
            isCompleted ? 'text-green-800' : isFailed ? 'text-red-800' : 'text-blue-800'
          }`}>
            {isCompleted && 'Analysis Complete'}
            {isFailed    && 'Analysis Failed'}
            {session.status === 'PENDING'    && 'Queued — waiting for agent…'}
            {session.status === 'PROCESSING' && 'AI agents are researching your stocks…'}
          </p>
          {isFailed && session.errorMessage && (
            <p className="text-sm text-red-600 mt-0.5">{session.errorMessage}</p>
          )}
          {isRunning && (
            <p className="text-xs text-blue-600 mt-0.5">
              This typically takes 1–3 minutes. The page will update automatically.
            </p>
          )}
        </div>

        <span className={`text-xs font-mono font-bold px-2 py-0.5 rounded ${
          isCompleted ? 'bg-green-200 text-green-800' :
          isFailed    ? 'bg-red-200 text-red-800' :
                        'bg-blue-200 text-blue-800'
        }`}>
          {session.action}
        </span>
      </div>

      {/* ── Agent progress steps (while running) ──────────── */}
      {isRunning && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            { label: 'Market Research',   icon: '🔍' },
            { label: 'Technical Analysis',icon: '📊' },
            { label: 'Fundamentals',      icon: '📋' },
            { label: 'Decision Maker',    icon: '🧠' },
          ].map((step, i) => (
            <div key={i} className="flex flex-col items-center gap-2 p-3 bg-white border border-gray-100 rounded-xl text-center">
              <span className="text-2xl">{step.icon}</span>
              <span className="text-xs text-gray-500 font-medium">{step.label}</span>
              <Clock className="w-4 h-4 text-gray-300 animate-pulse" />
            </div>
          ))}
        </div>
      )}

      {/* ── Recommendations Grid ───────────────────────────── */}
      {isCompleted && session.recommendations.length > 0 && (
        <div>
          <h2 className="text-lg font-bold text-gray-800 mb-3">
            📈 Recommendations
            <span className="ml-2 text-sm font-normal text-gray-400">
              {session.recommendations.length} stock{session.recommendations.length !== 1 ? 's' : ''} analysed
            </span>
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {session.recommendations.map((rec) => (
              <RecommendationCard key={rec.symbol} rec={rec} />
            ))}
          </div>
        </div>
      )}

      {/* ── Agent Reports Accordion ────────────────────────── */}
      {isCompleted && (
        <div>
          <button
            onClick={() => setShowReports(!showReports)}
            className="flex items-center gap-2 text-sm font-semibold text-gray-600 hover:text-gray-900 transition-colors"
          >
            {showReports ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            {showReports ? 'Hide' : 'Show'} detailed agent reports
          </button>

          {showReports && (
            <div className="mt-3 space-y-2">
              {loadingReports ? (
                <div className="flex items-center gap-2 py-4 text-gray-400">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-sm">Loading agent reports…</span>
                </div>
              ) : (
                agentReports.map((report) => (
                  <AgentReportCard key={report.agentName} report={report} />
                ))
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

