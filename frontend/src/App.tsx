import { useState } from 'react';
import { BarChart2, RefreshCw } from 'lucide-react';
import { TickerForm } from './components/TickerForm';
import { ResultsDashboard } from './components/ResultsDashboard';
import { usePolling } from './hooks/usePolling';
import { submitAnalysis } from './api/marketApi';
import type { Action } from './types';

export default function App() {
  const [sessionId, setSessionId]   = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const { data: sessionData, error: pollError } = usePolling(sessionId);

  const handleSubmit = async (tickers: string[], action: Action) => {
    setSubmitError(null);
    setIsSubmitting(true);
    setSessionId(null);
    try {
      const response = await submitAnalysis({ tickers, action });
      setSessionId(response.sessionId);
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : 'Failed to start analysis. Please try again.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = () => {
    setSessionId(null);
    setSubmitError(null);
  };

  const showResults = sessionId !== null;

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* ── Header ──────────────────────────────────────────── */}
      <header className="bg-white border-b border-gray-100 shadow-sm">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-blue-600 rounded-xl flex items-center justify-center">
              <BarChart2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-black text-gray-900 leading-none">
                Share Market AI
              </h1>
              <p className="text-xs text-gray-400 mt-0.5">Powered by CrewAI + GPT-4o</p>
            </div>
          </div>
          {showResults && (
            <button
              onClick={handleReset}
              className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-800 transition-colors font-medium"
            >
              <RefreshCw className="w-4 h-4" />
              New Analysis
            </button>
          )}
        </div>
      </header>

      {/* ── Main ────────────────────────────────────────────── */}
      <main className="max-w-6xl mx-auto px-4 py-10">
        <div className={showResults ? 'grid grid-cols-1 lg:grid-cols-5 gap-8' : 'max-w-xl mx-auto'}>

          {/* Left: Form panel (always shown until analysis starts) */}
          {!showResults && (
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
              <div className="mb-6">
                <h2 className="text-2xl font-black text-gray-900">Analyse Stocks</h2>
                <p className="text-gray-500 text-sm mt-1">
                  Enter at least 5 ticker symbols. Our AI agents will browse the internet
                  and give you a detailed BUY / SELL / HOLD recommendation.
                </p>
              </div>
              {submitError && (
                <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
                  {submitError}
                </div>
              )}
              <TickerForm onSubmit={handleSubmit} isLoading={isSubmitting} />
            </div>
          )}

          {/* Left sidebar: compact form when results are showing */}
          {showResults && (
            <div className="lg:col-span-2">
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 sticky top-6">
                <h3 className="font-bold text-gray-800 mb-4">New Analysis</h3>
                <TickerForm onSubmit={handleSubmit} isLoading={isSubmitting} />
              </div>
            </div>
          )}

          {/* Right: Results panel */}
          {showResults && (
            <div className="lg:col-span-3">
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                {pollError && (
                  <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
                    Polling error: {pollError}
                  </div>
                )}
                {sessionData ? (
                  <ResultsDashboard session={sessionData} />
                ) : (
                  <div className="flex items-center gap-3 text-gray-400 py-8 justify-center">
                    <span className="animate-spin w-5 h-5 border-2 border-gray-300 border-t-blue-500 rounded-full inline-block" />
                    <span className="text-sm">Connecting to agent service…</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* ── Landing info cards ─────────────────────────────── */}
        {!showResults && (
          <div className="mt-12 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 max-w-5xl mx-auto">
            {[
              { icon: '🔍', title: 'Market Research',    desc: 'Latest news, analyst ratings and market sentiment' },
              { icon: '📊', title: 'Technical Analysis', desc: 'RSI, MACD, moving averages and chart patterns' },
              { icon: '📋', title: 'Fundamentals',       desc: 'P/E ratio, EPS, revenue growth and valuations' },
              { icon: '🧠', title: 'AI Decision',        desc: 'GPT-4o synthesises all data into a clear verdict' },
            ].map((card) => (
              <div key={card.title} className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
                <div className="text-3xl mb-3">{card.icon}</div>
                <h3 className="font-bold text-gray-800 text-sm">{card.title}</h3>
                <p className="text-xs text-gray-500 mt-1 leading-relaxed">{card.desc}</p>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

