import { Component, Input } from '@angular/core';
import { AgentReport } from '../../models';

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

@Component({
  selector: 'app-agent-report-card',
  standalone: true,
  imports: [],
  templateUrl: './agent-report-card.component.html',
})
export class AgentReportCardComponent {
  @Input({ required: true }) report!: AgentReport;

  isOpen = false;

  get colorClass(): string {
    return AGENT_COLORS[this.report.agentName] ?? 'bg-gray-100 text-gray-700';
  }

  get label(): string {
    return AGENT_LABELS[this.report.agentName] ?? this.report.agentName;
  }

  toggle(): void {
    this.isOpen = !this.isOpen;
  }
}

