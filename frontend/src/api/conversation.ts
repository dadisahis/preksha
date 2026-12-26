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
export interface ConversationResponse {
  id: string;
  status: 'answered' | 'clarification';
  answer: string;
  reference_date: string;
  language: string;
  narration_status: 'generated' | 'fallback';
  spending: SpendingResult | null;
}
export interface ConversationRequest {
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
