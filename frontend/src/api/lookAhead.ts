import { apiFetch } from './api';
import type { Day } from './lookBack';

export interface FutureEvent {
  id: string; date: string; direction: 'income' | 'expense'; amount_paise: number; label: string;
}
export interface FutureChange { event_id: string; date?: string; amount_paise?: number }
export interface LookAheadRequest {
  account_id: string; reference_date: string; end_date: string;
  opening_balance_paise: number | null;
  expected_events: FutureEvent[]; scenario_events: FutureEvent[];
  changes: FutureChange[]; assumptions_confirmed: boolean;
}
export interface LookAheadResult {
  request: LookAheadRequest;
  opening_balance_paise: number; opening_source: 'recorded' | 'confirmed';
  recorded_balance_date: string | null; baseline_events: FutureEvent[];
  comparison: {
    baseline: { days: Day[]; gaps: { start_date: string; last_shortfall_date: string; recovery_date: string | null; peak_shortfall_paise: number }[] };
    scenario: { days: Day[]; gaps: { start_date: string; last_shortfall_date: string; recovery_date: string | null; peak_shortfall_paise: number }[] };
    ending_balance_difference_paise: number;
  };
  notes: string[];
}
export async function runLookAhead(user: string, body: LookAheadRequest, signal: AbortSignal): Promise<LookAheadResult> {
  const response = await apiFetch('/api/users/' + user + '/look-ahead', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, signal, body: JSON.stringify(body),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(typeof error?.detail === 'string' ? error.detail : 'Unable to compare this future scenario.');
  }
  return response.json() as Promise<LookAheadResult>;
}

export type LookAheadRecommendationKind =
  | 'income_delay'
  | 'purchase_postponement'
  | 'subscription_pause'
  | 'spending_reduction'
  | 'cash_buffer';

export interface LookAheadRecommendation {
  key: string;
  kind: LookAheadRecommendationKind;
  title: string;
  rationale: string;
  account_id: string;
  horizon_days: number;
  reduction_percentage: number | null;
}

export interface LookAheadRecommendations {
  user_id: string;
  reference_date: string;
  source: 'model' | 'fallback' | 'no_data';
  items: LookAheadRecommendation[];
}

const lookAheadRecommendationRequests = new Map<string, Promise<LookAheadRecommendations>>();

export function getLookAheadRecommendations(
  user: string,
  reference: string,
  language: string,
  signal: AbortSignal,
  scriptStyle: 'native' | 'romanized' = 'native',
): Promise<LookAheadRecommendations> {
  const key = JSON.stringify([user, reference, language, scriptStyle]);
  let promise = lookAheadRecommendationRequests.get(key);
  if (!promise) {
    promise = apiFetch('/api/users/' + user + '/explore/look-ahead-recommendations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reference_date: reference, language, script_style: scriptStyle }),
    }).then(async response => {
      if (!response.ok) {
        const payload = await response.json().catch(() => null);
        throw new Error(typeof payload?.detail === 'string'
          ? payload.detail
          : 'Unable to prepare Look Ahead suggestions.');
      }
      const result = await response.json() as LookAheadRecommendations;
      if (result.user_id !== user) throw new Error('Look Ahead suggestions do not match the active profile.');
      return result;
    }).catch(error => {
      if (lookAheadRecommendationRequests.get(key) === promise) {
        lookAheadRecommendationRequests.delete(key);
      }
      throw error;
    });
    lookAheadRecommendationRequests.set(key, promise);
  }
  return new Promise((resolve, reject) => {
    if (signal.aborted) {
      reject(new DOMException('Request aborted', 'AbortError'));
      return;
    }
    const onAbort = () => reject(new DOMException('Request aborted', 'AbortError'));
    signal.addEventListener('abort', onAbort, { once: true });
    promise!.then(
      result => { signal.removeEventListener('abort', onAbort); resolve(result); },
      error => { signal.removeEventListener('abort', onAbort); reject(error); },
    );
  });
}
