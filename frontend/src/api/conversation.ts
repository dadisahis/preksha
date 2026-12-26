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
  operation: 'list_months' | 'monthly_totals' | 'highest_month';
  category: string | null;
  start_date: string | null;
  end_date: string | null;
}
export interface ConversationResponse {
  scope?: MonthlyScope | null;
  report?: { spec: { dimension: string; measure: string }; rows: { label: string; value: number }[];
    total: number; unit: 'INR_paise' | 'count'; first_record: string | null; last_record: string | null } | null;
  monthly?: { rows: { month: string; net_paise: number; purchases: number }[] } | null;
  presentation?: { type: 'table' | 'bar' | 'line'; dataset: 'months' | 'evidence' | 'report';
    x_key: 'month' | 'occurred_on' | 'label'; y_key: 'net_paise' | 'amount_paise' | 'value'; unit: 'INR_paise' | 'count' } | null;
  id: string;
  status: 'answered' | 'clarification';
  answer: string;
  reference_date: string;
  language: string;
  narration_status: 'generated' | 'fallback';
  spending: SpendingResult | null;
}
export interface ConversationRequest {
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
  const response = await fetch('/api/users/' + userId + '/conversation-turns', {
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
