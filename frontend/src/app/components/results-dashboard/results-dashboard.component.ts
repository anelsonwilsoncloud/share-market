import { Component, Input, OnChanges } from '@angular/core';
import { AgentReport, SessionStatusResponse } from '../../models';
import { MarketApiService } from '../../services/market-api.service';
import { RecommendationCardComponent } from '../recommendation-card/recommendation-card.component';
import { AgentReportCardComponent } from '../agent-report-card/agent-report-card.component';

@Component({
  selector: 'app-results-dashboard',
  standalone: true,
  imports: [RecommendationCardComponent, AgentReportCardComponent],
  templateUrl: './results-dashboard.component.html',
})
export class ResultsDashboardComponent implements OnChanges {
  @Input({ required: true }) session!: SessionStatusResponse;

  agentReports: AgentReport[] = [];
  showReports = false;
  loadingReports = false;

  readonly progressSteps = [
    { label: 'Market Research',    icon: '🔍' },
    { label: 'Technical Analysis', icon: '📊' },
    { label: 'Fundamentals',       icon: '📋' },
    { label: 'Decision Maker',     icon: '🧠' },
  ];

  constructor(private api: MarketApiService) {}

  ngOnChanges(): void {
    // Reset reports when a new session is provided
    if (this.agentReports.length > 0) {
      this.agentReports = [];
      this.showReports = false;
    }
  }

  get isCompleted(): boolean { return this.session.status === 'COMPLETED'; }
  get isFailed(): boolean    { return this.session.status === 'FAILED'; }
  get isRunning(): boolean   { return this.session.status === 'PENDING' || this.session.status === 'PROCESSING'; }

  get statusBannerClass(): string {
    if (this.isCompleted) return 'bg-green-50 border border-green-200';
    if (this.isFailed)    return 'bg-red-50 border border-red-200';
    return 'bg-blue-50 border border-blue-200';
  }

  get statusTextClass(): string {
    if (this.isCompleted) return 'text-green-800';
    if (this.isFailed)    return 'text-red-800';
    return 'text-blue-800';
  }

  get actionBadgeClass(): string {
    if (this.isCompleted) return 'bg-green-200 text-green-800';
    if (this.isFailed)    return 'bg-red-200 text-red-800';
    return 'bg-blue-200 text-blue-800';
  }

  toggleReports(): void {
    this.showReports = !this.showReports;
    if (this.showReports && this.isCompleted && this.agentReports.length === 0) {
      this.loadingReports = true;
      this.api.getAgentReports(this.session.sessionId).subscribe({
        next: (reports) => {
          this.agentReports = reports;
          this.loadingReports = false;
        },
        error: (err) => {
          console.error(err);
          this.loadingReports = false;
        },
      });
    }
  }
}

