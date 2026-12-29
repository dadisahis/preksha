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
