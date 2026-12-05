import { useState } from 'react';
import { Settings as SettingsIcon, Trash2 } from 'lucide-react';
import { useApp } from '../context/useApp';
import { LANGUAGE_OPTIONS, type SupportedLanguage } from '../translations';
import { clearOfflineCaches } from '../services/db';

export default function Settings() {
  const {
    language,
    setLanguage,
    offlineSyncEnabled,
    voiceEnabled,
    consentGiven,
    updateProfile,
    t,
  } = useApp();
  const hi = language !== 'en';
  const [cleared, setCleared] = useState(false);

  const handleClearCache = async () => {
    await clearOfflineCaches();
    setCleared(true);
    setTimeout(() => setCleared(false), 2000);
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <SettingsIcon className="w-6 h-6 text-green-700" />
          {t.nav.settings}
        </h1>
        <p className="text-sm text-slate-600 mt-0.5">
          {hi
            ? 'भाषा, ऑफ़लाइन कैश, वॉइस और डेटा प्राथमिकताएं चुनें।'
            : 'Configure language, offline caching, voice, and privacy preferences.'}
        </p>
      </div>

      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-5">
        <div>
          <label htmlFor="settings-lang" className="block text-sm font-bold text-slate-900 mb-1.5">
            {hi ? 'पसंदीदा भाषा' : 'Preferred Language'}
          </label>
          <select
            id="settings-lang"
            value={language}
            onChange={(e) => setLanguage(e.target.value as SupportedLanguage)}
            className="w-full sm:w-80 h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          >
            {LANGUAGE_OPTIONS.map((opt) => (
              <option key={opt.code} value={opt.code}>
                {opt.nativeLabel}
              </option>
            ))}
          </select>
          <p className="text-xs text-slate-500 mt-1.5">
            {hi
              ? 'हिन्दी और अंग्रेज़ी पूर्ण रूप से उपलब्ध हैं। भोजपुरी व मैथिली अभी आंशिक/बीटा स्तर पर हैं।'
              : 'Hindi and English are fully translated. Bhojpuri and Maithili are partial/experimental.'}
          </p>
        </div>

        <label className="flex items-center justify-between gap-3 py-2 border-t border-stone-200 cursor-pointer">
          <div>
            <div className="text-sm font-bold text-slate-900">
              {hi ? 'ऑफ़लाइन सिंक सक्षम करें' : 'Enable Offline Caching & Sync'}
            </div>
            <div className="text-xs text-slate-500">
              {hi
                ? 'नेटवर्क आने पर प्रोफाइल व सहेजे गए लेख अपने आप सिंक होंगे।'
                : 'Queue offline saves and sync automatically when internet returns.'}
            </div>
          </div>
          <input
            type="checkbox"
            checked={offlineSyncEnabled}
            onChange={(e) => updateProfile({ offlineSyncEnabled: e.target.checked })}
            className="w-5 h-5 accent-green-700"
          />
        </label>

        <label className="flex items-center justify-between gap-3 py-2 border-t border-stone-200 cursor-pointer">
          <div>
            <div className="text-sm font-bold text-slate-900">
              {hi ? 'वॉइस इनपुट और बोलकर उत्तर' : 'Voice Input & Spoken Replies'}
            </div>
            <div className="text-xs text-slate-500">
              {hi
                ? 'ब्राउज़र के समर्थन के अनुसार बोलकर सवाल पूछें और सुनें।'
                : 'Use browser speech recognition and speech synthesis where supported.'}
            </div>
          </div>
          <input
            type="checkbox"
            checked={voiceEnabled}
            onChange={(e) => updateProfile({ voiceEnabled: e.target.checked })}
            className="w-5 h-5 accent-green-700"
          />
        </label>

        <label className="flex items-center justify-between gap-3 py-2 border-t border-stone-200 cursor-pointer">
          <div>
            <div className="text-sm font-bold text-slate-900">
              {hi ? 'डेटा सहेजने की सहमति' : 'Save Farming History & Preferences'}
            </div>
            <div className="text-xs text-slate-500">
              {hi
                ? 'हम अनावश्यक व्यक्तिगत जानकारी नहीं मांगते।'
                : 'Only minimal farming context is stored for personalization.'}
            </div>
          </div>
          <input
            type="checkbox"
            checked={consentGiven}
            onChange={(e) => updateProfile({ consentGiven: e.target.checked })}
            className="w-5 h-5 accent-green-700"
          />
        </label>

        <div className="pt-2 border-t border-stone-200">
          <button
            type="button"
            onClick={handleClearCache}
            className="inline-flex items-center gap-2 px-4 h-10 rounded-xl border border-stone-300 bg-white text-xs font-bold text-slate-800 hover:bg-stone-50 cursor-pointer"
          >
            <Trash2 className="w-4 h-4 text-red-600" />
            <span>{cleared ? 'Offline Cache Cleared' : 'Clear Cached Weather/Mandi/Knowledge'}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
