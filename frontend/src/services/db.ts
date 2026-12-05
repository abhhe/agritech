import { openDB, type DBSchema, type IDBPDatabase } from 'idb';
import type { SupportedLanguage } from '../translations';

interface KisanSaathiDB extends DBSchema {
  preferences: {
    key: string;
    value: {
      key: string;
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
      clientId: string;
      updatedAt: number;
    };
  };
  weatherCache: {
    key: string;
    value: { district: string; data: unknown; updatedAt: number };
  };
  marketCache: {
    key: string;
    value: { cacheKey: string; data: unknown; updatedAt: number };
  };
  knowledgeCache: {
    key: string;
    value: { cacheKey: string; data: unknown; updatedAt: number };
  };
  drafts: {
    key: string;
    value: { key: string; text: string; updatedAt: number };
  };
  syncQueue: {
    key: number;
    value: {
      id?: number;
      type: 'profile' | 'recommendation' | 'article';
      payload: unknown;
      createdAt: number;
    };
    autoIncrement: true;
  };
}

let dbPromise: Promise<IDBPDatabase<KisanSaathiDB>> | null = null;

function getDB() {
  if (!dbPromise) {
    dbPromise = openDB<KisanSaathiDB>('kisan-saathi-ai-db', 1, {
      upgrade(db) {
        if (!db.objectStoreNames.contains('preferences')) {
          db.createObjectStore('preferences', { keyPath: 'key' });
        }
        if (!db.objectStoreNames.contains('weatherCache')) {
          db.createObjectStore('weatherCache', { keyPath: 'district' });
        }
        if (!db.objectStoreNames.contains('marketCache')) {
          db.createObjectStore('marketCache', { keyPath: 'cacheKey' });
        }
        if (!db.objectStoreNames.contains('knowledgeCache')) {
          db.createObjectStore('knowledgeCache', { keyPath: 'cacheKey' });
        }
        if (!db.objectStoreNames.contains('drafts')) {
          db.createObjectStore('drafts', { keyPath: 'key' });
        }
        if (!db.objectStoreNames.contains('syncQueue')) {
          db.createObjectStore('syncQueue', { keyPath: 'id', autoIncrement: true });
        }
      },
    });
  }
  return dbPromise;
}

export async function savePreferences(
  prefs: Omit<KisanSaathiDB['preferences']['value'], 'key' | 'updatedAt'>
) {
  const db = await getDB();
  await db.put('preferences', { key: 'user', ...prefs, updatedAt: Date.now() });
}

export async function loadPreferences() {
  const db = await getDB();
  return db.get('preferences', 'user');
}

export async function cacheWeather(district: string, data: unknown) {
  const db = await getDB();
  await db.put('weatherCache', { district, data, updatedAt: Date.now() });
}

export async function getCachedWeather<T>(district: string): Promise<T | null> {
  const db = await getDB();
  const row = await db.get('weatherCache', district);
  return row ? (row.data as T) : null;
}

export async function cacheMarket(cacheKey: string, data: unknown) {
  const db = await getDB();
  await db.put('marketCache', { cacheKey, data, updatedAt: Date.now() });
}

export async function getCachedMarket<T>(cacheKey: string): Promise<T | null> {
  const db = await getDB();
  const row = await db.get('marketCache', cacheKey);
  return row ? (row.data as T) : null;
}

export async function cacheKnowledge(cacheKey: string, data: unknown) {
  const db = await getDB();
  await db.put('knowledgeCache', { cacheKey, data, updatedAt: Date.now() });
}

export async function getCachedKnowledge<T>(cacheKey: string): Promise<T | null> {
  const db = await getDB();
  const row = await db.get('knowledgeCache', cacheKey);
  return row ? (row.data as T) : null;
}

export async function saveDraft(key: string, text: string) {
  const db = await getDB();
  await db.put('drafts', { key, text, updatedAt: Date.now() });
}

export async function getDraft(key: string): Promise<string> {
  const db = await getDB();
  const row = await db.get('drafts', key);
  return row?.text ?? '';
}

export async function enqueueSync(
  type: 'profile' | 'recommendation' | 'article',
  payload: unknown
) {
  const db = await getDB();
  await db.add('syncQueue', { type, payload, createdAt: Date.now() });
}

export async function getSyncQueue() {
  const db = await getDB();
  return db.getAll('syncQueue');
}

export async function removeSyncItem(id: number) {
  const db = await getDB();
  await db.delete('syncQueue', id);
}

export async function clearOfflineCaches() {
  const db = await getDB();
  await Promise.all([
    db.clear('weatherCache'),
    db.clear('marketCache'),
    db.clear('knowledgeCache'),
    db.clear('drafts'),
  ]);
}
