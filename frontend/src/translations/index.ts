import { en, type AppTranslations } from './en';
import { hi } from './hi';
import { bho } from './bho';
import { mai } from './mai';

export type SupportedLanguage = 'hi' | 'en' | 'bho' | 'mai';
export type { AppTranslations };

export const LANGUAGE_OPTIONS: Array<{
  code: SupportedLanguage;
  nativeLabel: string;
  note?: string;
}> = [
  { code: 'hi', nativeLabel: 'हिन्दी (Hindi)' },
  { code: 'en', nativeLabel: 'English' },
  { code: 'bho', nativeLabel: 'भोजपुरी (Bhojpuri - Partial/Beta)', note: 'Partial UI & AI prompt support' },
  { code: 'mai', nativeLabel: 'मैथिली (Maithili - Partial/Beta)', note: 'Partial UI & AI prompt support' },
];

const DICT: Record<SupportedLanguage, AppTranslations> = { hi, en, bho, mai };

export function getTranslations(lang: string): AppTranslations {
  return DICT[(lang as SupportedLanguage) in DICT ? (lang as SupportedLanguage) : 'hi'];
}
