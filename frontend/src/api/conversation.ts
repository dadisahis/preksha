import type { BreakdownView, ComponentType, ShareParams } from './visualization.generated';
import { apiFetch } from './api';

export interface SpendingResult {
  user_id: string;
  category: string | null;
  resolved_categories: string[] | null;
  account_ids: string[];
  start_date: string;
  end_date: string;
  currency_code: string;
  gross_spent_paise: number;
  refunds_paise: number;
  net_spent_paise: number;
  transaction_count: number;
  evidence: { id: string; account_id: string; occurred_on: string; category: string | null; amount_paise: number }[];
  evidence_truncated: boolean;
}
export interface MonthlyScope {
  operation: 'list_months' | 'monthly_totals' | 'highest_month' | 'financial_report';
  tags?: string[];
  category: string | null;
  measure?: string | null;
  dimension?: string | null;
  ordering?: string | null;
  payment_channel?: string | null;
  account_kind?: string | null;
  start_date: string | null;
  end_date: string | null;
}
export interface FinancialMetric {
  label: string;
  unit: 'INR_paise' | 'percent' | 'days' | 'months' | 'date' | 'count';
  value: number | string | null;
  unavailable_reason: string | null;
  basis: 'observed' | 'projected' | 'hypothetical';
  tone: 'neutral' | 'positive' | 'warning';
}
export interface FinancialDataset {
  granularity?: 'day' | 'week' | 'month' | 'quarter' | 'year' | null;
  kind: 'cash_flow' | 'comparison' | 'commitments' | 'breakdown';
  label: string;
  unit: 'INR_paise' | 'count';
  points: { date: string; balance_paise: number; alternative_paise: number | null }[];
  events: { date: string; amount_paise: number; description: string;
    direction: 'income' | 'expense'; status: 'confirmed' | 'anticipated' }[];
  rows: { label: string; value: number }[];
}
export interface FinancialComponent {
  type: ComponentType;
  params?: ShareParams | null;
  metric_ref: string | null;
  dataset_ref: string | null;
  label: string | null;
}
export interface ExecutionResult {
  context: { reference_date: string; start_date: string | null; end_date: string | null;
    basis: 'observed' | 'projected' | 'hypothetical'; currency: string; assumptions: string[] };
  metrics: Record<string, FinancialMetric>;
  datasets: Record<string, FinancialDataset>;
}
export interface FollowUp {
  key: string;
  label: string;
  question: string;
}
export interface LookAheadDraft {
  kind: 'income_delay' | 'purchase' | 'purchase_postponement' | 'subscription_pause' | 'spending_reduction' | 'cash_buffer';
  question: string;
  amount_mention: string | null;
  delay_days: number | null;
}
export interface ConversationResponse {
  simulation?: import('./lookBack').SimulationArtifact | null;
  look_back?: import('./lookBack').LookBackResult | null;
  look_ahead_draft?: LookAheadDraft | null;
  follow_ups?: FollowUp[];
  confidence?: {
    score: number;
    level: 'high' | 'moderate' | 'low' | 'insufficient';
    reasons: string[];
  } | null;
  verification?: {
    steps: { key: string; label: string; detail: string; status: 'completed' | 'limited' }[];
    assumptions: string[];
  } | null;
  execution?: ExecutionResult | null;
  components?: FinancialComponent[];
  scope?: MonthlyScope | null;
  report?: { spec: { dimension: string; measure: string }; rows: { label: string; value: number }[];
    total: number; unit: 'INR_paise' | 'count'; first_record: string | null; last_record: string | null } | null;
  monthly?: { rows: { month: string; net_paise: number; purchases: number }[] } | null;
  presentation?: { type: BreakdownView; dataset: 'months' | 'evidence' | 'report';
    x_key: 'month' | 'occurred_on' | 'label'; y_key: 'net_paise' | 'amount_paise' | 'value'; unit: 'INR_paise' | 'count' } | null;
  id: string;
  status: 'answered' | 'clarification' | 'unsupported' | 'no_data';
  answer: string;
  highlights?: string[];
  reference_date: string;
  language: string;
  script_style?: 'native' | 'romanized';
  narration_status: 'generated' | 'fallback';
  spending: SpendingResult | null;
}
export interface ConversationRequest {
  scenario_id?: string;
  scenario_revision?: number;
  follow_up_key?: string;
  previous_result_id?: string;
  previous_scope?: MonthlyScope | null;
  text: string;
  reference_date?: string;
  language: string;
  language_mode: 'auto' | 'selected';
  script_style: 'native' | 'romanized';
  history: { role: 'user' | 'assistant'; content: string }[];
}
export async function sendConversationTurn(
  userId: string, body: ConversationRequest, signal: AbortSignal,
): Promise<ConversationResponse> {
  const response = await apiFetch('/api/users/' + userId + '/conversation-turns', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body), signal,
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const detail = typeof payload?.detail === 'string' ? payload.detail : 'Unable to answer this question. Please try again.';
    throw new Error(detail);
  }
  return response.json() as Promise<ConversationResponse>;
}
