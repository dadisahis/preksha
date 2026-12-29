import { apiFetch } from './api';

export interface TransactionTag { id: string; name: string; description: string | null }
export interface ManagedTransaction {
  id: string;
  account_id: string;
  occurred_on: string;
  amount_paise: number;
  kind: 'income' | 'expense' | 'transfer' | 'adjustment';
  category: string | null;
  description: string | null;
  counterparty_name: string | null;
  payment_channel: string | null;
  transaction_reference: string | null;
  tags: TransactionTag[];
}
export interface ManagedTransactions {
  items: ManagedTransaction[];
  total: number;
  income_count: number;
  expense_count: number;
  transfer_count: number;
}
export interface ImportRow {
  id: string;
  row_index: number;
  occurred_on: string | null;
  amount_paise: number | null;
  kind: ManagedTransaction['kind'] | null;
  description: string;
  counterparty_name: string | null;
  payment_channel: string | null;
  transaction_reference: string | null;
  category: string | null;
  confidence: number | null;
  source_page: number | null;
  status: 'review' | 'ready' | 'added' | 'duplicate' | 'invalid';
  duplicate: boolean;
  tags: TransactionTag[];
}
export interface StatementImport {
  id: string;
  status: 'submitting' | 'processing' | 'review' | 'completed' | 'failed';
  original_filename: string;
  language: string;
  institution_name: string | null;
  account_suffix: string | null;
  account_id: string | null;
  error_message: string | null;
  created_at: string;
  rows: ImportRow[];
}

async function checkedJson<T>(response: Response, fallback: string): Promise<T> {
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : fallback);
  }
  return response.json() as Promise<T>;
}

export async function getTransactionTags(user: string, signal: AbortSignal) {
  return checkedJson<TransactionTag[]>(await apiFetch(`/api/users/${user}/transaction-tags`, { signal }), 'Unable to load tags.');
}
export async function createTransactionTag(user: string, name: string, description?: string | null) {
  return checkedJson<TransactionTag>(await apiFetch(`/api/users/${user}/transaction-tags`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, description }),
  }), 'Unable to create tag.');
}
export async function getManagedTransactions(user: string, query: URLSearchParams, signal: AbortSignal) {
  const suffix = query.size ? `?${query.toString()}` : '';
  return checkedJson<ManagedTransactions>(await apiFetch(`/api/users/${user}/managed-transactions${suffix}`, { signal }), 'Unable to load transactions.');
}
export async function updateTransaction(user: string, id: string, body: { category?: string | null; tag_ids?: string[] }) {
  return checkedJson<ManagedTransaction>(await apiFetch(`/api/users/${user}/transactions/${id}`, {
    method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  }), 'Unable to update this transaction.');
}
export async function uploadStatement(user: string, file: File, signal: AbortSignal) {
  const response = await apiFetch(`/api/users/${user}/statement-imports`, {
    method: 'POST', signal, headers: { 'Content-Type': 'application/pdf', 'X-Filename': encodeURIComponent(file.name) }, body: file,
  });
  return checkedJson<{ id: string; status: string }>(response, 'Unable to upload this statement.');
}
export async function getStatementImport(user: string, id: string, signal: AbortSignal, accountId?: string) {
  const query = accountId ? `?account_id=${encodeURIComponent(accountId)}` : '';
  return checkedJson<StatementImport>(await apiFetch(`/api/users/${user}/statement-imports/${id}${query}`, { signal }), 'Unable to load this import.');
}
export async function updateImportRow(user: string, job: string, row: string, body: {
  occurred_on?: string | null; amount_paise?: number | null; kind?: ManagedTransaction['kind'] | null;
  description?: string | null; category?: string | null; tag_ids?: string[]; reviewed?: boolean;
}) {
  return checkedJson<ImportRow>(await apiFetch(`/api/users/${user}/statement-imports/${job}/rows/${row}`, {
    method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  }), 'Unable to save this statement row.');
}
export async function approveStatement(user: string, job: string, account_id: string, row_ids: string[]) {
  return checkedJson<{ job_id: string; added: number; duplicates: number; status: string }>(
    await apiFetch(`/api/users/${user}/statement-imports/${job}/approve`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ account_id, row_ids }),
    }), 'Unable to add these transactions.');
}
