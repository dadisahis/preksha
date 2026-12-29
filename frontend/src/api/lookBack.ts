import { apiFetch } from './api';
export interface LookBackRequest {
  category: string;
  percentage: number;
  merchant?: string | null;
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
  const response = await apiFetch('/api/users/' + user + '/look-back', {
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
  presentation?: {
    execution: import('./conversation').ExecutionResult;
    components: import('./conversation').FinancialComponent[];
    source: 'calculated' | 'model' | 'fallback';
  } | null;
}
export async function getSimulation(user: string, id: string, signal: AbortSignal): Promise<SimulationArtifact> {
  const response = await apiFetch('/api/users/' + user + '/look-back/scenarios/' + id, { signal });
  if (!response.ok) throw new Error(response.status === 410
    ? 'This scenario is no longer available. Return to chat and run it again.'
    : 'Unable to open this scenario.');
  const artifact = await response.json() as SimulationArtifact;
  if (artifact.user_id !== user || artifact.id !== id || artifact.type !== 'look_back')
    throw new Error('This scenario does not belong to the active profile.');
  return artifact;
}

export async function executeScenario(user: string, request: LookBackRequest, signal: AbortSignal, current?: SimulationArtifact | null): Promise<SimulationArtifact> {
  const response = await apiFetch('/api/users/' + user + '/look-back/scenarios', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, signal,
    body: JSON.stringify({ request, scenario_id: current?.id ?? null, expected_revision: current?.revision ?? null }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'Unable to execute this scenario.');
  }
  return response.json() as Promise<SimulationArtifact>;
}


export interface ScenarioRecommendation {
  key: string;
  title: string;
  rationale: string;
  request: LookBackRequest;
  observed_net_paise: number;
  purchase_count: number;
}
export interface ExploreRecommendations {
  user_id: string;
  reference_date: string;
  start_date: string;
  end_date: string;
  source: 'model' | 'fallback' | 'no_data';
  items: ScenarioRecommendation[];
}
interface RecommendationRequest {
  promise: Promise<ExploreRecommendations>;
  expiresAt: number | null;
}
const recommendationRequests = new Map<string, RecommendationRequest>();
const recommendationCacheMs = 5 * 60 * 1000;

function waitForRecommendation(promise: Promise<ExploreRecommendations>, signal: AbortSignal) {
  if (signal.aborted) return Promise.reject(new DOMException('Request aborted', 'AbortError'));
  return new Promise<ExploreRecommendations>((resolve, reject) => {
    const onAbort = () => reject(new DOMException('Request aborted', 'AbortError'));
    signal.addEventListener('abort', onAbort, { once: true });
    promise.then(
      result => { signal.removeEventListener('abort', onAbort); resolve(result); },
      error => { signal.removeEventListener('abort', onAbort); reject(error); },
    );
  });
}

export function getRecommendations(
  user: string,
  reference: string,
  language: string,
  signal: AbortSignal,
  scriptStyle: 'native' | 'romanized' = 'native',
): Promise<ExploreRecommendations> {
  const key = JSON.stringify([user, reference, language, scriptStyle]);
  let entry = recommendationRequests.get(key);
  if (entry && entry.expiresAt !== null && entry.expiresAt <= Date.now()) {
    recommendationRequests.delete(key);
    entry = undefined;
  }
  if (!entry) {
    let request!: RecommendationRequest;
    const promise = (async () => {
      const response = await apiFetch('/api/users/' + user + '/explore/recommendations', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reference_date: reference, language, script_style: scriptStyle }),
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => null);
        if (response.status === 429) {
          const retryAfter = Number(response.headers.get('Retry-After'));
          const wait = Number.isFinite(retryAfter) && retryAfter > 0 ? ` Try again in about ${retryAfter} seconds.` : '';
          throw new Error(`Scenario suggestions are temporarily rate limited.${wait} You can still create a custom scenario.`);
        }
        throw new Error(typeof payload?.detail === 'string'
          ? payload.detail
          : 'Unable to prepare scenario suggestions. You can still create a custom scenario.');
      }
      const result = await response.json() as ExploreRecommendations;
      if (result.user_id !== user) throw new Error('Scenario suggestions do not match the active profile.');
      request.expiresAt = Date.now() + recommendationCacheMs;
      return result;
    })().catch(error => {
      if (recommendationRequests.get(key) === request) recommendationRequests.delete(key);
      throw error;
    });
    request = { promise, expiresAt: null };
    entry = request;
    recommendationRequests.set(key, entry);
  }
  return waitForRecommendation(entry.promise, signal);
}
export async function selectPresentation(user: string, artifact: SimulationArtifact, signal: AbortSignal): Promise<SimulationArtifact> {
  const response = await apiFetch('/api/users/' + user + '/look-back/scenarios/' + artifact.id + '/presentation', {
    method: 'POST', signal, headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ expected_revision: artifact.revision }),
  });
  if (!response.ok) throw new Error('Using the calculated view for this result.');
  return response.json() as Promise<SimulationArtifact>;
}
