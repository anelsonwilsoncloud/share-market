import { Component, OnDestroy } from '@angular/core';
import { Subscription } from 'rxjs';
import { TickerFormComponent } from './components/ticker-form/ticker-form.component';
import { ResultsDashboardComponent } from './components/results-dashboard/results-dashboard.component';
import { MarketApiService } from './services/market-api.service';
import { PollingService } from './services/polling.service';
import { Action, SessionStatusResponse } from './models';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [TickerFormComponent, ResultsDashboardComponent],
  templateUrl: './app.component.html',
})
export class AppComponent implements OnDestroy {
  sessionId: string | null = null;
  submitError: string | null = null;
  isSubmitting = false;
  sessionData: SessionStatusResponse | null = null;
  pollError: string | null = null;

  private pollSub?: Subscription;

  readonly infoCards = [
    { icon: '🔍', title: 'Market Research',    desc: 'Latest news, analyst ratings and market sentiment' },
    { icon: '📊', title: 'Technical Analysis', desc: 'RSI, MACD, moving averages and chart patterns' },
    { icon: '📋', title: 'Fundamentals',       desc: 'P/E ratio, EPS, revenue growth and valuations' },
    { icon: '🧠', title: 'AI Decision',        desc: 'GPT-4o synthesises all data into a clear verdict' },
  ];

  constructor(
    private api: MarketApiService,
    private polling: PollingService,
  ) {}

  get showResults(): boolean {
    return this.sessionId !== null;
  }

  handleSubmit(payload: { tickers: string[]; action: Action }): void {
    this.submitError = null;
    this.isSubmitting = true;
    this.sessionId = null;
    this.sessionData = null;
    this.pollError = null;
    this.pollSub?.unsubscribe();

    this.api.submitAnalysis({ tickers: payload.tickers, action: payload.action }).subscribe({
      next: (response) => {
        this.sessionId = response.sessionId;
        this.isSubmitting = false;
        this.startPolling(response.sessionId);
      },
      error: (err: Error) => {
        this.submitError = err.message || 'Failed to start analysis. Please try again.';
        this.isSubmitting = false;
      },
    });
  }

  handleReset(): void {
    this.pollSub?.unsubscribe();
    this.sessionId = null;
    this.submitError = null;
    this.sessionData = null;
    this.pollError = null;
  }

  private startPolling(sessionId: string): void {
    this.pollSub = this.polling.pollSession(sessionId).subscribe({
      next: (data) => (this.sessionData = data),
      error: (err: Error) => (this.pollError = err.message || 'Polling error'),
    });
  }

  ngOnDestroy(): void {
    this.pollSub?.unsubscribe();
  }
}

