import { useState } from 'react';
import { ChevronDown, ChevronUp, Bot } from 'lucide-react';
import type { AgentReport } from '../types';

interface Props {
  report: AgentReport;
}

const AGENT_COLORS: Record<string, string> = {
  MarketResearchAgent:      'bg-blue-100 text-blue-800',
  TechnicalAnalysisAgent:   'bg-purple-100 text-purple-800',
  FundamentalAnalysisAgent: 'bg-orange-100 text-orange-800',
  DecisionMakerAgent:       'bg-green-100 text-green-800',
};

const AGENT_LABELS: Record<string, string> = {
  MarketResearchAgent:      '🔍 Market Research',
  TechnicalAnalysisAgent:   '📊 Technical Analysis',
  FundamentalAnalysisAgent: '📋 Fundamental Analysis',
  DecisionMakerAgent:       '🧠 Decision Maker',
};

export function AgentReportCard({ report }: Props) {
  const [isOpen, setIsOpen] = useState(false);
  const colorClass = AGENT_COLORS[report.agentName] ?? 'bg-gray-100 text-gray-700';
  const label      = AGENT_LABELS[report.agentName] ?? report.agentName;

  return (
    <div className="border border-gray-200 rounded-xl overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between p-4 bg-white hover:bg-gray-50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <Bot className="w-5 h-5 text-gray-400" />
          <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${colorClass}`}>
            {label}
          </span>
        </div>
        {isOpen ? (
          <ChevronUp className="w-4 h-4 text-gray-400" />
        ) : (
          <ChevronDown className="w-4 h-4 text-gray-400" />
        )}
      </button>

      {isOpen && (
        <div className="border-t border-gray-100 bg-gray-50 p-4">
          <pre className="text-xs text-gray-700 whitespace-pre-wrap leading-relaxed font-mono overflow-auto max-h-96">
            {report.rawOutput}
          </pre>
        </div>
      )}
    </div>
  );
}

