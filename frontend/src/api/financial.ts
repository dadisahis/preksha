import { apiFetch } from "./api";
export interface UserData {
  id: string;
  display_name: string;
  email: string;
  phone_number: string | null;
  country_code: string;
  preferred_languages: string[];
}
export interface BalanceData {
  id: string;
  account_id: string;
  as_of: string;
  balance_paise: number;
}
export interface AccountData {
  id: string;
  name: string;
  kind: string;
  institution_name: string | null;
  currency_code: string;
  account_suffix: string | null;
  latest_balance: BalanceData | null;
}
export interface ScheduledData {
  id: string;
  account_id: string;
  direction: 'inflow' | 'outflow';
  amount_paise: number;
  scheduled_date: string;
  description: string;
  category: string | null;
  settled_amount_paise: number;
  remaining_amount_paise: number;
  is_essential: boolean;
  allows_reduction: boolean;
  allows_postponement: boolean;
}
export interface TransactionData {
  id: string;
  account_id: string;
  occurred_on: string;
  amount_paise: number;
  kind: string;
  description: string | null;
  payment_channel: string | null;
}
export interface OverviewData {
  as_of: string;
  currency_code: string;
  available_balance_paise: number | null;
  balance_data_complete: boolean;
  period_start: string;
  period_end: string;
  income_paise: number;
  spending_paise: number;
  cash_inflow_paise: number;
  cash_outflow_paise: number;
  net_cash_flow_paise: number;
  upcoming_outflow_paise: number;
  upcoming: ScheduledData[];
}

export async function getData<T>(path: string, signal: AbortSignal): Promise<T> {
  const response = await apiFetch('/api' + path, { signal });
  if (!response.ok) throw new Error('Unable to load financial data (HTTP ' + response.status + ').');
  return response.json() as Promise<T>;
}
