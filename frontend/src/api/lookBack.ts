export interface LookBackRequest {
  category: 'food_delivery' | 'dining_out' | 'discretionary';
  percentage: number;
  start_date: string;
  end_date: string;
  account_ids: string[];
  replay_account_id: string | null;
}
export interface Day {
  date: string; closing_balance_paise: number; income_paise: number;
  expenses_paise: number; other_net_paise: number; funding_required_paise: number;
}
interface Gap {
  start_date: string; last_shortfall_date: string; recovery_date: string | null;
  duration_days: number; peak_shortfall_paise: number;
}
export interface LookBackResult {
  request: LookBackRequest;
  actual_net_paise: number; hypothetical_net_paise: number; reduction_paise: number;
  accounts: {
    account_id: string; actual_net_paise: number; hypothetical_net_paise: number;
    reduction_paise: number; refunds_paise: number; protected_paise: number;
    changes: { entry_id: string; occurred_on: string; original_paise: number; hypothetical_paise: number }[];
  }[];
  replay: null | {
    baseline: { days: Day[]; gaps: Gap[] };
    scenario: { days: Day[]; gaps: Gap[] };
    ending_balance_difference_paise: number;
  };
  notes: string[];
}
export async function runLookBack(user: string, body: LookBackRequest, signal: AbortSignal): Promise<LookBackResult> {
  const response = await fetch('/api/users/' + user + '/look-back', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, signal, body: JSON.stringify(body),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(typeof error?.detail === 'string' ? error.detail : 'Unable to run this comparison. Check your dates and accounts.');
  }
  return response.json();
}

export interface SimulationArtifact {
  id: string;
  type: 'look_back';
  user_id: string;
  revision: number;
  reference_date: string;
  result: LookBackResult;
}
export async function getSimulation(user: string, id: string, signal: AbortSignal): Promise<SimulationArtifact> {
  const response = await fetch('/api/users/' + user + '/look-back/scenarios/' + id, { signal });
  if (!response.ok) throw new Error(response.status === 410
    ? 'This scenario is no longer available. Return to chat and run it again.'
    : 'Unable to open this scenario.');
  const artifact = await response.json() as SimulationArtifact;
  if (artifact.user_id !== user || artifact.id !== id || artifact.type !== 'look_back')
    throw new Error('This scenario does not belong to the active profile.');
  return artifact;
}

export async function executeScenario(user: string, request: LookBackRequest, signal: AbortSignal, current?: SimulationArtifact | null): Promise<SimulationArtifact> {
  const response = await fetch('/api/users/' + user + '/look-back/scenarios', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, signal,
    body: JSON.stringify({ request, scenario_id: current?.id ?? null, expected_revision: current?.revision ?? null }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'Unable to execute this scenario.');
  }
  return response.json() as Promise<SimulationArtifact>;
}
