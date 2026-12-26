export type PersonaId = 'ananya' | 'ramesh';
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

export const PERSONAS: Record<PersonaId, PersonaProfile> = {
  ananya: {
    id: 'ananya',
    name: 'Ananya Rao',
    role: 'Salaried Software Engineer',
    city: 'Bengaluru',
    avatar: '/images/ananya.png',
    profileLabel: 'Salaried overview',
    greetingDate: 'Friday, 25 December',
    availableBalance: 180000,
    monthlyIncome: 70000,
    monthlyIncomeNote: 'Confirmed salary · 1st',
    monthlyExpense: 40000,
    monthlyExpenseNote: 'Rent, bills & living',
    monthlySurplus: 30000,
    savingsRateLabel: '42.8% savings rate',
    runwayMonths: '4.5 months',
    runwayNote:
      'At ₹40,000/mo expenses, your cash covers 4.5 months with ₹18,500 in upcoming obligations due soon.',
    upcomingTotal: 18500,
    upcomingObligations: [
      {
        id: 'sip-nifty',
        dayLabel: '28',
        monthLabel: 'Dec',
        title: 'SIP — Nifty 50 Index',
        subtitle: 'Auto-debit · Scheduled investment',
        amount: -5000,
      },
      {
        id: 'house-rent',
        dayLabel: '01',
        monthLabel: 'Jan',
        title: 'House Rent',
        subtitle: 'UPI mandate · Fixed monthly',
        amount: -11000,
      },
      {
        id: 'wifi-electricity',
        dayLabel: '05',
        monthLabel: 'Jan',
        title: 'Wi-Fi & Electricity',
        subtitle: 'Utility bills · Estimated',
        amount: -2500,
      },
    ],
    promptSuggestions: [
      'How much did I spend on groceries last month?',
      'How much did I spend on food delivery last month?',
      'How much did I spend on transport last month?',
    ],
    email: 'ananya.rao@example.com',
    phone: '+91 98XXX XX412',
    languageOrder: ['EN', 'HINGLISH', 'HI'],
  },
  ramesh: {
    id: 'ramesh',
    name: 'Ramesh Sharma',
    role: 'Self-employed Electrician',
    city: 'Jaipur',
    avatar: '/images/ramesh.png',
    profileLabel: 'Self-employed · Irregular income',
    greetingDate: 'Friday, 25 December',
    availableBalance: 12000,
    monthlyIncome: 48000,
    monthlyIncomeNote: 'Anticipated client work · Variable',
    monthlyExpense: 28500,
    monthlyExpenseNote: 'EMI, household & school fees',
    monthlySurplus: 19500,
    savingsRateLabel: 'Variable cash cushion',
    runwayMonths: '10 days',
    runwayNote:
      'Starting with ₹12,000 confirmed cash, three upcoming obligations create a temporary ₹3,000 gap before your client payment arrives.',
    upcomingTotal: 15000,
    upcomingObligations: [
      {
        id: 'loan-emi',
        dayLabel: '05',
        monthLabel: 'Jan',
        title: 'Loan EMI',
        subtitle: 'Confirmed balance → ₹6,000',
        amount: -6000,
      },
      {
        id: 'household',
        dayLabel: '10',
        monthLabel: 'Jan',
        title: 'Household expenses',
        subtitle: 'Confirmed balance → ₹2,000',
        amount: -4000,
      },
      {
        id: 'school-fees',
        dayLabel: '15',
        monthLabel: 'Jan',
        title: 'School fees (Funding gap)',
        subtitle: 'Projected balance → −₹3,000',
        amount: -5000,
        isFundingGapTrigger: true,
      },
      {
        id: 'client-payment',
        dayLabel: '20',
        monthLabel: 'Jan',
        title: 'Client payment (Anticipated)',
        subtitle: '20th baseline · 27th if delayed',
        amount: 18000,
        isAnticipated: true,
      },
    ],
    promptSuggestions: [
      'How much did I spend on groceries last month?',
      'How much did I spend on food delivery last month?',
      'How much did I spend on transport last month?',
    ],
    email: 'ramesh.sharma@example.com',
    phone: '+91 97XXX XX809',
    languageOrder: ['HINGLISH', 'HI', 'EN'],
  },
};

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
