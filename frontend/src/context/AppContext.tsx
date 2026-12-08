import React, { useEffect, useState } from 'react';
import { getTranslations } from '../translations';
import {
  enqueueSync,
  getSyncQueue,
  loadPreferences,
  removeSyncItem,
  savePreferences,
} from '../services/db';
import { api } from '../services/api';
import { AppContext, type FarmerState } from './useApp';

function getInitialClientId(): string {
  const existing = localStorage.getItem('kisan_client_id');
  if (existing) return existing;
  const generated = `farmer-${Math.random().toString(36).slice(2, 10)}`;
  localStorage.setItem('kisan_client_id', generated);
  return generated;
}

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<FarmerState>({
    name: 'Kisan',
    district: 'Patna',
    village: '',
    language: 'hi',
    landAreaAcres: 2.0,
    soilType: 'Young Alluvium (Khadar)',
    irrigationAvailable: 'Tubewell',
    primaryCrop: 'Paddy',
    cropsGrown: 'Paddy, Wheat',
    offlineSyncEnabled: true,
    voiceEnabled: true,
    consentGiven: true,
  });
  const [isOnline, setIsOnline] = useState<boolean>(navigator.onLine);
  const [clientId, setClientIdState] = useState<string>(getInitialClientId);
  const [authUser, setAuthUser] = useState<string | null>(() =>
    localStorage.getItem('kisan_auth_user')
  );
  const [authRole, setAuthRoleState] = useState<string>(() =>
    localStorage.getItem('mandisetu_auth_role') || 'farmer'
  );

  const setAuthRole = (role: string) => {
    localStorage.setItem('mandisetu_auth_role', role);
    setAuthRoleState(role);
  };

  const setClientId = (id: string) => {
    localStorage.setItem('kisan_client_id', id);
    setClientIdState(id);
  };

  const flushSyncQueue = async () => {
    if (!navigator.onLine) return;
    try {
      const queue = await getSyncQueue();
      for (const item of queue) {
        try {
          if (item.type === 'profile') {
            await api.upsertProfile(item.payload as Record<string, unknown>);
          } else if (item.type === 'recommendation') {
            await api.saveRecommendation(item.payload as Record<string, unknown>);
          } else if (item.type === 'article') {
            await api.saveArticle(item.payload as Parameters<typeof api.saveArticle>[0]);
          }
          if (item.id !== undefined) await removeSyncItem(item.id);
        } catch {
          // retain in queue for retry
        }
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    document.documentElement.lang =
      state.language === 'en' ? 'en' : state.language === 'te' ? 'te' : 'hi';
  }, [state.language]);

  useEffect(() => {
    loadPreferences()
      .then((prefs) => {
        if (prefs) {
          setState({
            name: prefs.name || 'Kisan',
            district: prefs.district || 'Patna',
            village: prefs.village || '',
            language: prefs.language || 'hi',
            landAreaAcres: prefs.landAreaAcres || 2.0,
            soilType: prefs.soilType || 'Young Alluvium (Khadar)',
            irrigationAvailable: prefs.irrigationAvailable || 'Tubewell',
            primaryCrop: prefs.primaryCrop || 'Paddy',
            cropsGrown: prefs.cropsGrown || 'Paddy, Wheat',
            offlineSyncEnabled: prefs.offlineSyncEnabled ?? true,
            voiceEnabled: prefs.voiceEnabled ?? true,
            consentGiven: prefs.consentGiven ?? true,
          });
        }
      })
      .catch(() => undefined);

    const onOnline = () => {
      setIsOnline(true);
      flushSyncQueue().catch(() => undefined);
    };
    const onOffline = () => setIsOnline(false);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    return () => {
      window.removeEventListener('online', onOnline);
      window.removeEventListener('offline', onOffline);
    };
  }, []);

  const updateProfile = (patch: Partial<FarmerState>) => {
    setState((prev) => {
      const next = { ...prev, ...patch };
      savePreferences({ ...next, clientId }).catch(() => undefined);

      const apiPayload = {
        client_id: clientId,
        name: next.name,
        preferred_language: next.language,
        village: next.village,
        district: next.district,
        primary_crop: next.primaryCrop,
        crops_grown: next.cropsGrown,
        land_area_acres: next.landAreaAcres,
        soil_type: next.soilType,
        irrigation_available: next.irrigationAvailable,
        consent_given: next.consentGiven,
      };

      if (navigator.onLine && next.offlineSyncEnabled) {
        api.upsertProfile(apiPayload).catch(() => {
          enqueueSync('profile', apiPayload).catch(() => undefined);
        });
      } else if (next.offlineSyncEnabled) {
        enqueueSync('profile', apiPayload).catch(() => undefined);
      }
      return next;
    });
  };

  return (
    <AppContext.Provider
      value={{
        ...state,
        setDistrict: (district) => updateProfile({ district }),
        setLanguage: (language) => updateProfile({ language }),
        updateProfile,
        setClientId,
        isOnline,
        clientId,
        authUser,
        setAuthUser,
        authRole,
        setAuthRole,
        t: getTranslations(state.language),
      }}
    >
      {children}
    </AppContext.Provider>
  );
}
