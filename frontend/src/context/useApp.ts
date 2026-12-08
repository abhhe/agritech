import { createContext, useContext } from 'react';
import type { AppTranslations, SupportedLanguage } from '../translations';

export interface FarmerState {
  name: string;
  district: string;
  village: string;
  language: SupportedLanguage;
  landAreaAcres: number;
  soilType: string;
  irrigationAvailable: string;
  primaryCrop: string;
  cropsGrown: string;
  offlineSyncEnabled: boolean;
  voiceEnabled: boolean;
  consentGiven: boolean;
}

export interface AppContextValue extends FarmerState {
  setDistrict: (d: string) => void;
  setLanguage: (l: SupportedLanguage) => void;
  updateProfile: (next: Partial<FarmerState>) => void;
  setClientId: (id: string) => void;
  isOnline: boolean;
  clientId: string;
  authUser: string | null;
  setAuthUser: (u: string | null) => void;
  authRole: string;
  setAuthRole: (r: string) => void;
  t: AppTranslations;
}

export const AppContext = createContext<AppContextValue | null>(null);

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
