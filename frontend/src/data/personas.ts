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
  questionIdeas: { kind: 'Trend' | 'Compare' | 'Understand' | 'What if'; text: string }[];
  email: string;
  phone: string;
  languageOrder: LanguageCode[];
}

const profiles = {
  ravi: {
    name: 'Ravi Kumar', role: 'Gig delivery worker', city: 'Delhi NCR',
    email: 'ravi.kumar@example.com', languageOrder: ['HI', 'EN'],
    questionIdeas: [
      { kind: 'Trend', text: 'How has my fuel spending changed over the last few months?' },
      { kind: 'Compare', text: 'How did my delivery income compare across recent months?' },
      { kind: 'Understand', text: 'Which expenses take the largest share of my income?' },
      { kind: 'What if', text: 'What if a delivery payment arrived ten days late?' },
      { kind: 'Trend', text: 'Are my monthly earnings becoming more or less steady?' },
      { kind: 'Compare', text: 'Did I spend more on fuel or food last month?' },
      { kind: 'Understand', text: 'Which days had the tightest cash balance?' },
      { kind: 'What if', text: 'What if I reduced nonessential spending by 15%?' },
    ],
  },
  meera: {
    name: 'Meera Nair', role: 'Salaried software professional', city: 'Bengaluru',
    email: 'meera.nair@example.com', languageOrder: ['ML', 'EN', 'KN'],
    questionIdeas: [
      { kind: 'Trend', text: 'How has my food delivery spending changed month to month?' },
      { kind: 'Compare', text: 'How did dining out compare with groceries last month?' },
      { kind: 'Understand', text: 'Which categories account for most of my spending?' },
      { kind: 'What if', text: 'What if I spent 20% less on food delivery?' },
      { kind: 'Trend', text: 'Is my monthly spending rising or falling?' },
      { kind: 'Compare', text: 'How did this month’s spending compare with last month?' },
      { kind: 'Understand', text: 'How much of my income remained after expenses last month?' },
      { kind: 'What if', text: 'Could I handle a ten-day salary delay?' },
    ],
  },
  asha: {
    name: 'Asha Patil', role: 'Kirana store owner', city: 'Pune',
    email: 'asha.patil@example.com', languageOrder: ['MR', 'HI', 'EN'],
    questionIdeas: [
      { kind: 'Trend', text: 'How have my monthly receipts changed recently?' },
      { kind: 'Compare', text: 'How did income compare with expenses last month?' },
      { kind: 'Understand', text: 'Which costs took the largest share of my spending?' },
      { kind: 'What if', text: 'What if a customer payment arrived two weeks late?' },
      { kind: 'Trend', text: 'Which months had the most uneven cash flow?' },
      { kind: 'Compare', text: 'Was my grocery spending higher than the month before?' },
      { kind: 'Understand', text: 'When did my balance fall lowest last month?' },
      { kind: 'What if', text: 'What if I postponed a nonessential purchase?' },
    ],
  },
  harpreet: {
    name: 'Harpreet Kaur', role: 'Home bakery owner', city: 'Ludhiana',
    email: 'harpreet.kaur@example.com', languageOrder: ['PA', 'HI', 'EN'],
    questionIdeas: [
      { kind: 'Trend', text: 'How have my monthly customer receipts changed?' },
      { kind: 'Compare', text: 'How did income compare with household costs last month?' },
      { kind: 'Understand', text: 'Which expenses use most of my cash each month?' },
      { kind: 'What if', text: 'What if a customer payment arrived a week late?' },
      { kind: 'Trend', text: 'Is my spending steadier than my income?' },
      { kind: 'Compare', text: 'Did I spend more on groceries or other essentials?' },
      { kind: 'Understand', text: 'When are my largest payments usually due?' },
      { kind: 'What if', text: 'What if I set aside more cash before school fees?' },
    ],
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
      questionIdeas: [...profile.questionIdeas],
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
