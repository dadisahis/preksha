export type PersonaId = 'ravi' | 'meera' | 'asha' | 'harpreet';
import type { LanguageCode } from './languages';
export type { LanguageCode } from './languages';
export type ExploreMode = 'look-ahead' | 'look-back';

export interface Obligation {
  id: string;
  dayLabel: string;
  monthLabel?: string;
  title: string;
  subtitle: string;
  amount: number; // positive for inflow, negative for outflow
  isAnticipated?: boolean;
  isFundingGapTrigger?: boolean;
}

export interface PersonaProfile {
  id: PersonaId;
  name: string;
  role: string;
  city: string;
  avatar: string;
  profileLabel: string;
  greetingDate: string;
  availableBalance: number;
  monthlyIncome: number;
  monthlyIncomeNote: string;
  monthlyExpense: number;
  monthlyExpenseNote: string;
  monthlySurplus: number;
  savingsRateLabel: string;
  runwayMonths: string;
  runwayNote: string;
  upcomingTotal: number;
  upcomingObligations: Obligation[];
  promptSuggestions: string[];
  email: string;
  phone: string;
  languageOrder: LanguageCode[];
}

const profiles = {
  ravi: {
    name: 'Ravi Kumar', role: 'Gig delivery worker', city: 'Delhi NCR',
    email: 'ravi.kumar@example.com', languageOrder: ['HI', 'EN'],
    promptSuggestions: ['What were my fuel expenses last month?', 'Which month had the highest spending?', 'Show my spending by category'],
  },
  meera: {
    name: 'Meera Nair', role: 'Salaried software professional', city: 'Bengaluru',
    email: 'meera.nair@example.com', languageOrder: ['ML', 'EN', 'KN'],
    promptSuggestions: ['How much did I spend on food delivery?', 'Show my spending by month', 'Show my spending by category'],
  },
  asha: {
    name: 'Asha Patil', role: 'Kirana store owner', city: 'Pune',
    email: 'asha.patil@example.com', languageOrder: ['MR', 'HI', 'EN'],
    promptSuggestions: ['Show my spending by category', 'Which month had the highest expenses?', 'How much did I spend on groceries?'],
  },
  harpreet: {
    name: 'Harpreet Kaur', role: 'Home bakery owner', city: 'Ludhiana',
    email: 'harpreet.kaur@example.com', languageOrder: ['PA', 'HI', 'EN'],
    promptSuggestions: ['Show my spending by month', 'How much did I spend on groceries?', 'Show my spending by category'],
  },
} as const;

export const PERSONA_IDS = Object.keys(profiles) as PersonaId[];

export const PERSONAS: Record<PersonaId, PersonaProfile> = Object.fromEntries(
  PERSONA_IDS.map((id) => {
    const profile = profiles[id];
    return [id, {
      id, ...profile, avatar: '', profileLabel: profile.role,
      greetingDate: '', availableBalance: 0, monthlyIncome: 0,
      monthlyIncomeNote: '', monthlyExpense: 0, monthlyExpenseNote: '',
      monthlySurplus: 0, savingsRateLabel: '', runwayMonths: '',
      runwayNote: '', upcomingTotal: 0, upcomingObligations: [], phone: 'Not provided',
      languageOrder: [...profile.languageOrder],
      promptSuggestions: [...profile.promptSuggestions],
    }];
  }),
) as unknown as Record<PersonaId, PersonaProfile>;

export interface FoodDeliveryHistoryPoint {
  month: string;
  actualSpend: number;
  actualBalance: number;
}

export const ANANYA_LOOK_BACK_HISTORY: FoodDeliveryHistoryPoint[] = [
  { month: 'Jul', actualSpend: 3300, actualBalance: 152000 },
  { month: 'Aug', actualSpend: 3500, actualBalance: 157500 },
  { month: 'Sep', actualSpend: 3400, actualBalance: 163000 },
  { month: 'Oct', actualSpend: 3600, actualBalance: 168500 },
  { month: 'Nov', actualSpend: 3700, actualBalance: 174200 },
  { month: 'Dec', actualSpend: 3500, actualBalance: 180000 },
];
