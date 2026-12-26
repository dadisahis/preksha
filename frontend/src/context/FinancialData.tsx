import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { PERSONAS, type LanguageCode, type PersonaId, type PersonaProfile } from '@/data/personas';
import { useAppSelector } from '@/store';
import {
  getData, type AccountData, type OverviewData, type TransactionData, type UserData,
} from '@/api/financial';

// The synthetic dataset evaluates March history from this fixed reference date.
export const DEMO_AS_OF = '2027-04-01';
const EMAILS: Record<PersonaId, string> = {
  ramesh: 'ramesh@example.test',
  ananya: 'ananya.demo@preksha.in',
};

interface FinancialData {
  user: UserData;
  overview: OverviewData;
  accounts: AccountData[];
  transactions: TransactionData[];
  persona: PersonaProfile;
}
interface LoadState {
  personaId: PersonaId;
  data: FinancialData | null;
  error: string | null;
}
interface ContextValue {
  data: FinancialData | null;
  error: string | null;
  loading: boolean;
  reload: () => void;
}
const FinancialContext = createContext<ContextValue | null>(null);

function dateLabel(value: string, options: Intl.DateTimeFormatOptions): string {
  return new Intl.DateTimeFormat('en-IN', options).format(new Date(value + 'T12:00:00'));
}

function toPersona(id: PersonaId, user: UserData, overview: OverviewData): PersonaProfile {
  const month = dateLabel(overview.period_start, { month: 'long', year: 'numeric' });
  const languages = user.preferred_languages.map((tag): LanguageCode | null => {
    if (tag.toLowerCase().startsWith('hi')) return 'HI';
    if (tag.toLowerCase().startsWith('en')) return 'EN';
    return null;
  }).filter((language): language is LanguageCode => language !== null);
  return {
    ...PERSONAS[id],
    name: user.display_name,
    email: user.email,
    phone: user.phone_number ?? 'Not provided',
    languageOrder: languages,
    greetingDate: 'As of ' + dateLabel(overview.as_of, { day: 'numeric', month: 'long', year: 'numeric' }),
    availableBalance: (overview.available_balance_paise ?? 0) / 100,
    monthlyIncome: overview.income_paise / 100,
    monthlyIncomeNote: 'Income received during ' + month,
    monthlyExpense: overview.spending_paise / 100,
    monthlyExpenseNote: 'Expenses during ' + month + ', excluding transfers',
    monthlySurplus: overview.net_cash_flow_paise / 100,
    savingsRateLabel: month + ' net cash movement',
    runwayMonths: '—',
    runwayNote: 'No runway estimate available.',
    upcomingTotal: overview.upcoming_outflow_paise / 100,
    upcomingObligations: overview.upcoming.filter((item) => item.remaining_amount_paise > 0).map((item) => ({
      id: item.id,
      dayLabel: dateLabel(item.scheduled_date, { day: '2-digit' }),
      monthLabel: dateLabel(item.scheduled_date, { month: 'short' }),
      title: item.description,
      subtitle: (item.direction === 'inflow' ? 'Expected receipt' : 'Scheduled payment') + ' · ' + item.scheduled_date,
      amount: (item.direction === 'inflow' ? 1 : -1) * item.remaining_amount_paise / 100,
      isAnticipated: item.direction === 'inflow',
    })),
  };
}

export function FinancialDataProvider({ children }: { children: ReactNode }) {
  const personaId = useAppSelector((state) => state.app.personaId);
  const [revision, setRevision] = useState(0);
  const [state, setState] = useState<LoadState | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    setState(null);
    async function load() {
      try {
        const users = await getData<UserData[]>('/users', controller.signal);
        const user = users.find((item) => item.email === EMAILS[personaId]);
        if (!user) throw new Error('No stored financial data for ' + PERSONAS[personaId].name + '. Ramesh is available in the current seed.');
        const base = '/users/' + user.id;
        const [overview, accounts, transactions] = await Promise.all([
          getData<OverviewData>(base + '/overview?as_of=' + DEMO_AS_OF, controller.signal),
          getData<AccountData[]>(base + '/accounts?as_of=' + DEMO_AS_OF, controller.signal),
          getData<TransactionData[]>(base + '/transactions?as_of=' + DEMO_AS_OF + '&limit=10', controller.signal),
        ]);
        if (!controller.signal.aborted) setState({
          personaId, error: null, data: {
            user, overview, accounts, transactions, persona: toPersona(personaId, user, overview),
          },
        });
      } catch (error) {
        if (!controller.signal.aborted) setState({
          personaId, data: null,
          error: error instanceof Error ? error.message : 'Unable to load financial data.',
        });
      }
    }
    void load();
    return () => controller.abort();
  }, [personaId, revision]);
  const current = state?.personaId === personaId ? state : null;
  return (
    <FinancialContext.Provider value={{
      data: current?.data ?? null, error: current?.error ?? null,
      loading: current === null, reload: () => setRevision((value) => value + 1),
    }}>
      {children}
    </FinancialContext.Provider>
  );
}

export function useFinancialData(): ContextValue {
  const value = useContext(FinancialContext);
  if (!value) throw new Error('FinancialDataProvider is missing');
  return value;
}
