import { useEffect, useRef, useState } from 'react';
import { getSessionStatus } from '../api/marketApi';
import type { SessionStatusResponse } from '../types';

const POLL_INTERVAL_MS = 3000;

export function usePolling(sessionId: string | null) {
  const [data, setData] = useState<SessionStatusResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    if (!sessionId) return;

    const poll = async () => {
      try {
        const result = await getSessionStatus(sessionId);
        setData(result);

        if (result.status === 'COMPLETED' || result.status === 'FAILED') {
          if (intervalRef.current) clearInterval(intervalRef.current);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Polling error');
        if (intervalRef.current) clearInterval(intervalRef.current);
      }
    };

    // Poll immediately, then on interval
    void poll();
    intervalRef.current = setInterval(poll, POLL_INTERVAL_MS);

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [sessionId]);

  return { data, error };
}

