import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { PERSONAS, type LanguageCode, type PersonaId, type PersonaProfile } from '@/data/personas';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useAppSelector } from '@/store';
import {
  getData, type AccountData, type OverviewData, type UserData,
} from '@/api/financial';
import { getManagedTransactions, type ManagedTransaction } from '@/api/transactions';
import { getRecommendations, type ExploreRecommendations } from '@/api/lookBack';

const EMAILS: Record<PersonaId, string> = {
  ravi: 'ravi.kumar@example.com',
  meera: 'meera.nair@example.com',
  asha: 'asha.patil@example.com',
  harpreet: 'harpreet.kaur@example.com',
};

interface FinancialData {
  user: UserData;
  overview: OverviewData;
  accounts: AccountData[];
  transactions: ManagedTransaction[];
  persona: PersonaProfile;
}
interface LoadState {
  personaId: PersonaId;
  data: FinancialData | null;
  error: string | null;
}
interface ContextValue {
  data: FinancialData | null;
  recommendations: ExploreRecommendations | null;
  recommendationsLoading: boolean;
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
    return LANGUAGE_OPTIONS.find((option) => option.locale === tag && option.scriptStyle === 'native')?.code ?? null;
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
  const language = useAppSelector((state) => state.app.language);
  const [revision, setRevision] = useState(0);
  const [state, setState] = useState<LoadState | null>(null);
  const [recommendationState, setRecommendationState] = useState<{ key: string; data: ExploreRecommendations } | null>(null);
  const [recommendationResolvedKey, setRecommendationResolvedKey] = useState<string | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    setState(null);
    async function load() {
      try {
        const users = await getData<UserData[]>('/users', controller.signal);
        const user = users.find((item) => item.email === EMAILS[personaId]);
        if (!user) throw new Error('No financial records are available for ' + PERSONAS[personaId].name + '.');
        const base = '/users/' + user.id;
        const overview = await getData<OverviewData>(base + '/overview', controller.signal);
        const recentQuery = new URLSearchParams({ end_date: overview.as_of, limit: '5', offset: '0' });
        const [accounts, recent] = await Promise.all([
          getData<AccountData[]>(base + '/accounts?as_of=' + overview.as_of, controller.signal),
          getManagedTransactions(user.id, recentQuery, controller.signal),
        ]);
        if (!controller.signal.aborted) setState({
          personaId, error: null, data: {
            user, overview, accounts, transactions: recent.items, persona: toPersona(personaId, user, overview),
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
  const userId = current?.data?.user.id;
  const asOf = current?.data?.overview.as_of;
  const hasTransactions = Boolean(current?.data?.transactions.length);
  const locale = LANGUAGE_OPTIONS.find((option) => option.code === language)?.locale ?? LANGUAGE_OPTIONS[0].locale;
  const scriptStyle = LANGUAGE_OPTIONS.find((option) => option.code === language)?.scriptStyle ?? 'native';
  const recommendationKey = userId && asOf ? JSON.stringify([userId, asOf, locale, scriptStyle]) : null;
  useEffect(() => {
    if (!userId || !asOf || !hasTransactions || !recommendationKey) return;
    const controller = new AbortController();
    void getRecommendations(userId, asOf, locale, controller.signal, scriptStyle).then((result) => {
      if (!controller.signal.aborted) setRecommendationState({ key: recommendationKey, data: result });
    }).catch(() => {
      // Home keeps its starter questions when suggestions are unavailable.
    }).finally(() => {
      if (!controller.signal.aborted) setRecommendationResolvedKey(recommendationKey);
    });
    return () => controller.abort();
  }, [userId, asOf, locale, scriptStyle, hasTransactions, recommendationKey]);
  return (
    <FinancialContext.Provider value={{
      data: current?.data ?? null, error: current?.error ?? null,
      recommendations: recommendationState?.key === recommendationKey ? recommendationState.data : null,
      recommendationsLoading: Boolean(hasTransactions && recommendationKey &&
        recommendationResolvedKey !== recommendationKey),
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
