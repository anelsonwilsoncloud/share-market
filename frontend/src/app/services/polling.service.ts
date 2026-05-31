import { Injectable } from '@angular/core';
import { Observable, interval, switchMap, takeWhile, startWith } from 'rxjs';
import { MarketApiService } from './market-api.service';
import { SessionStatusResponse } from '../models';

const POLL_INTERVAL_MS = 3000;

@Injectable({ providedIn: 'root' })
export class PollingService {
  constructor(private api: MarketApiService) {}

  /**
   * Polls session status every 3 s.
   * Completes automatically when status becomes COMPLETED or FAILED
   * (but still emits that final value).
   */
  pollSession(sessionId: string): Observable<SessionStatusResponse> {
    return interval(POLL_INTERVAL_MS).pipe(
      startWith(0),
      switchMap(() => this.api.getSessionStatus(sessionId)),
      takeWhile(
        (data) => data.status !== 'COMPLETED' && data.status !== 'FAILED',
        true, // inclusive — emit the terminal value too
      ),
    );
  }
}

