import { en, type AppTranslations } from './en';
import { hi } from './hi';
import { te } from './te';
import { bho } from './bho';
import { mai } from './mai';

export type SupportedLanguage = 'te' | 'hi' | 'en' | 'bho' | 'mai';
export type { AppTranslations };

export const LANGUAGE_OPTIONS: Array<{
  code: SupportedLanguage;
  nativeLabel: string;
  note?: string;
}> = [
  { code: 'te', nativeLabel: 'తెలుగు (Telugu)' },
  { code: 'hi', nativeLabel: 'हिन्दी (Hindi)' },
  { code: 'en', nativeLabel: 'English' },
];

const DICT: Record<SupportedLanguage, AppTranslations> = { te, hi, en, bho, mai };

export function getTranslations(lang: string): AppTranslations {
  return DICT[(lang as SupportedLanguage) in DICT ? (lang as SupportedLanguage) : 'hi'];
}
