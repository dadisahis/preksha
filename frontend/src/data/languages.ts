export type LanguageCode = 'EN' | 'HI' | 'HINGLISH' | 'BN' | 'GU' | 'KN' | 'ML' | 'MR' | 'OD' | 'PA' | 'TA' | 'TE';

export interface LanguageOption {
  code: LanguageCode;
  label: string;
  short: string;
  locale: string;
  scriptStyle: 'native' | 'romanized';
}
export const LANGUAGE_OPTIONS: LanguageOption[] = [
  { code: 'EN', label: 'English', short: 'EN', locale: 'en-IN', scriptStyle: 'native' },
  { code: 'HI', label: 'हिन्दी', short: 'HI', locale: 'hi-IN', scriptStyle: 'native' },
  { code: 'BN', label: 'বাংলা', short: 'BN', locale: 'bn-IN', scriptStyle: 'native' },
  { code: 'GU', label: 'ગુજરાતી', short: 'GU', locale: 'gu-IN', scriptStyle: 'native' },
  { code: 'KN', label: 'ಕನ್ನಡ', short: 'KN', locale: 'kn-IN', scriptStyle: 'native' },
  { code: 'ML', label: 'മലയാളം', short: 'ML', locale: 'ml-IN', scriptStyle: 'native' },
  { code: 'MR', label: 'मराठी', short: 'MR', locale: 'mr-IN', scriptStyle: 'native' },
  { code: 'OD', label: 'ଓଡ଼ିଆ', short: 'OD', locale: 'od-IN', scriptStyle: 'native' },
  { code: 'PA', label: 'ਪੰਜਾਬੀ', short: 'PA', locale: 'pa-IN', scriptStyle: 'native' },
  { code: 'TA', label: 'தமிழ்', short: 'TA', locale: 'ta-IN', scriptStyle: 'native' },
  { code: 'TE', label: 'తెలుగు', short: 'TE', locale: 'te-IN', scriptStyle: 'native' },
  { code: 'HINGLISH', label: 'Hinglish', short: 'Hinglish', locale: 'hi-IN', scriptStyle: 'romanized' },
];
