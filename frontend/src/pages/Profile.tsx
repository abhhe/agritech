import React, { useEffect, useState } from 'react';
import { Bookmark, Check, History, LogOut, MessageSquare, Trash2, User } from 'lucide-react';
import {
  BIHAR_DISTRICTS,
  BIHAR_SOIL_TYPES,
  IRRIGATION_SOURCES,
} from '../constants/bihar';
import { useApp } from '../context/useApp';
import {
  api,
  type ConversationSummary,
  type DiagnosisHistoryItem,
  type SavedRecommendationItem,
} from '../services/api';

export default function Profile() {
  const {
    name,
    district,
    village,
    landAreaAcres,
    soilType,
    irrigationAvailable,
    cropsGrown,
    updateProfile,
    clientId,
    setClientId,
    authUser,
    setAuthUser,
    setAuthRole,
    isOnline,
    language,
    t,
  } = useApp();
  const hi = language !== 'en';

  const [draft, setDraft] = useState<{
    name?: string;
    district?: string;
    village?: string;
    area?: string;
    soil?: string;
    irrigation?: string;
    crops?: string;
  }>({});
  const formName = draft.name ?? name;
  const formDistrict = draft.district ?? district;
  const formVillage = draft.village ?? village;
  const formArea = draft.area ?? String(landAreaAcres);
  const formSoil = draft.soil ?? soilType;
  const formIrrigation = draft.irrigation ?? irrigationAvailable;
  const formCrops = draft.crops ?? cropsGrown;
  const [savedFlag, setSavedFlag] = useState(false);

  // Optional Account Auth
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [authRoleInput, setAuthRoleInput] = useState<'farmer' | 'buyer' | 'fpo_admin'>('farmer');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [diagnoses, setDiagnoses] = useState<DiagnosisHistoryItem[]>([]);
  const [savedRecs, setSavedRecs] = useState<SavedRecommendationItem[]>([]);

  useEffect(() => {
    if (!isOnline) return;
    api.listConversations(clientId).then((r) => setConversations(Array.isArray(r) ? r : [])).catch(() => undefined);
    api.getDiagnosisHistory(clientId).then((r) => setDiagnoses(Array.isArray(r) ? r : [])).catch(() => undefined);
    api.listSavedRecommendations(clientId).then((r) => setSavedRecs(Array.isArray(r) ? r : [])).catch(() => undefined);
  }, [clientId, isOnline]);

  const handleSaveProfile = (e: React.FormEvent) => {
    e.preventDefault();
    updateProfile({
      name: formName.trim() || 'Kisan',
      district: formDistrict,
      village: formVillage.trim(),
      landAreaAcres: parseFloat(formArea) || 2.0,
      soilType: formSoil,
      irrigationAvailable: formIrrigation,
      cropsGrown: formCrops.trim() || 'Paddy, Wheat',
    });
    setSavedFlag(true);
    setTimeout(() => setSavedFlag(false), 2000);
  };

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    try {
      const res =
        authMode === 'register'
          ? await api.register({
              username,
              password,
              role: authRoleInput,
              name: formName,
              state: 'Bihar',
              district: formDistrict,
              village: formVillage,
              preferred_language: language,
            })
          : await api.login({ username, password });
      localStorage.setItem('kisan_auth_token', res.token);
      localStorage.setItem('kisan_auth_user', res.username);
      setAuthUser(res.username);
      setAuthRole(res.role || 'farmer');
      setClientId(res.client_id);
      setPassword('');
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Authentication failed.');
    }
  };

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore
    }
    localStorage.removeItem('kisan_auth_token');
    localStorage.removeItem('kisan_auth_user');
    localStorage.removeItem('mandisetu_auth_role');
    setAuthUser(null);
    setAuthRole('farmer');
  };

  const deleteConv = async (id: number) => {
    setConversations((prev) => prev.filter((c) => c.id !== id));
    if (isOnline) api.deleteConversation(id).catch(() => undefined);
  };

  const deleteRec = async (id: number) => {
    setSavedRecs((prev) => prev.filter((r) => r.id !== id));
    if (isOnline) api.deleteRecommendation(id).catch(() => undefined);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <User className="w-6 h-6 text-green-700" />
            {t.nav.profile}
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            {hi
              ? 'अपना खेत विवरण अपडेट करें और पिछली बातचीत व सिफारिशें देखें।'
              : 'Manage your farm profile, saved recommendations, and conversation history.'}
          </p>
        </div>

        {authUser && (
          <button
            type="button"
            onClick={handleLogout}
            className="inline-flex items-center gap-1.5 px-3.5 h-10 rounded-xl border border-stone-300 text-xs font-semibold hover:bg-stone-50 cursor-pointer"
          >
            <LogOut className="w-4 h-4" />
            <span>Logout ({authUser})</span>
          </button>
        )}
      </div>

      {/* Optional Account Box */}
      {!authUser && (
        <form onSubmit={handleAuth} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-base font-bold text-slate-900">
              {hi ? 'वैकल्पिक खाता लॉगिन / पंजीकरण' : 'Optional Account Login / Register'}
            </h2>
            <button
              type="button"
              onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}
              className="text-xs font-bold text-green-700 hover:underline cursor-pointer"
            >
              {authMode === 'login' ? 'Create new account' : 'Already have an account? Login'}
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              type="text"
              required
              minLength={3}
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              aria-label="Username"
              placeholder="Username (e.g. ramesh_patna)"
              className="h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              aria-label="Password"
              placeholder="Password (min 6 chars)"
              className="h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
            {authMode === 'register' && (
              <select
                value={authRoleInput}
                onChange={(e) => setAuthRoleInput(e.target.value as 'farmer' | 'buyer' | 'fpo_admin')}
                aria-label="Account Role"
                className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              >
                <option value="farmer">Farmer</option>
                <option value="buyer">Buyer</option>
                <option value="fpo_admin">FPO Admin</option>
              </select>
            )}
            <button
              type="submit"
              className="h-11 px-5 rounded-xl bg-green-700 text-white font-bold text-sm hover:bg-green-800 cursor-pointer"
            >
              {authMode === 'login' ? 'Login' : 'Register'}
            </button>
          </div>
          {authError && <div className="text-xs text-red-700">{authError}</div>}
          <div className="pt-2 border-t border-stone-200 flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold text-slate-500">Quick Demo Accounts:</span>
            <button
              type="button"
              onClick={async () => {
                setAuthError(null);
                try {
                  const res = await api.login({ username: 'demo_farmer', password: 'demo1234' });
                  localStorage.setItem('kisan_auth_token', res.token);
                  localStorage.setItem('kisan_auth_user', res.username);
                  setAuthUser(res.username);
                  setAuthRole(res.role || 'farmer');
                  setClientId(res.client_id);
                } catch (err) {
                  setAuthError(err instanceof Error ? err.message : 'Demo login failed.');
                }
              }}
              className="px-3 py-1.5 rounded-lg bg-amber-50 border border-amber-300 text-amber-900 text-xs font-bold hover:bg-amber-100 cursor-pointer"
            >
              Demo Farmer (demo_farmer)
            </button>
            <button
              type="button"
              onClick={async () => {
                setAuthError(null);
                try {
                  const res = await api.login({ username: 'demo_admin', password: 'demo1234' });
                  localStorage.setItem('kisan_auth_token', res.token);
                  localStorage.setItem('kisan_auth_user', res.username);
                  setAuthUser(res.username);
                  setAuthRole(res.role || 'admin');
                  setClientId(res.client_id);
                } catch (err) {
                  setAuthError(err instanceof Error ? err.message : 'Demo login failed.');
                }
              }}
              className="px-3 py-1.5 rounded-lg bg-stone-100 border border-stone-300 text-slate-800 text-xs font-bold hover:bg-stone-200 cursor-pointer"
            >
              Demo Admin (demo_admin)
            </button>
          </div>
        </form>
      )}

      {/* Profile Form */}
      <form onSubmit={handleSaveProfile} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label htmlFor="prof-name" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'नाम' : 'Display Name'}
            </label>
            <input
              id="prof-name"
              type="text"
              value={formName}
              onChange={(e) => setDraft((d) => ({ ...d, name: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
          </div>
          <div>
            <label htmlFor="prof-district" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'जिला' : 'District'}
            </label>
            <select
              id="prof-district"
              value={formDistrict}
              onChange={(e) => setDraft((d) => ({ ...d, district: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {BIHAR_DISTRICTS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="prof-village" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'गाँव / प्रखंड' : 'Village'}
            </label>
            <input
              id="prof-village"
              type="text"
              value={formVillage}
              onChange={(e) => setDraft((d) => ({ ...d, village: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
          </div>
          <div>
            <label htmlFor="prof-area" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'भूमि क्षेत्र (एकड़)' : 'Land Area (Acres)'}
            </label>
            <input
              id="prof-area"
              type="number"
              step="0.5"
              value={formArea}
              onChange={(e) => setDraft((d) => ({ ...d, area: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
          </div>
          <div>
            <label htmlFor="prof-soil" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'मिट्टी का प्रकार' : 'Soil Type'}
            </label>
            <select
              id="prof-soil"
              value={formSoil}
              onChange={(e) => setDraft((d) => ({ ...d, soil: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {BIHAR_SOIL_TYPES.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="prof-irr" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'सिंचाई स्रोत' : 'Irrigation Source'}
            </label>
            <select
              id="prof-irr"
              value={formIrrigation}
              onChange={(e) => setDraft((d) => ({ ...d, irrigation: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {IRRIGATION_SOURCES.map((ir) => (
                <option key={ir} value={ir}>{ir}</option>
              ))}
            </select>
          </div>
          <div className="sm:col-span-2">
            <label htmlFor="prof-crops" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'उगाई जाने वाली फसलें' : 'Crops Grown'}
            </label>
            <input
              id="prof-crops"
              type="text"
              value={formCrops}
              onChange={(e) => setDraft((d) => ({ ...d, crops: e.target.value }))}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 text-sm"
            />
          </div>
        </div>

        <button
          type="submit"
          className="inline-flex items-center gap-1.5 px-6 h-11 rounded-xl bg-green-700 text-white font-bold text-sm hover:bg-green-800 cursor-pointer"
        >
          {savedFlag ? <Check className="w-4 h-4" /> : null}
          <span>{savedFlag ? t.common.saved : t.common.save}</span>
        </button>
      </form>

      {/* Past Conversations */}
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <MessageSquare className="w-4 h-4 text-green-700" />
          {hi ? 'AI बातचीत इतिहास' : 'Conversation History'}
        </h2>
        {conversations.length === 0 ? (
          <p className="text-xs text-slate-500">No conversations yet.</p>
        ) : (
          <div className="space-y-2">
            {conversations.map((c) => (
              <div key={c.id} className="flex items-center justify-between gap-2 bg-stone-50 rounded-xl px-3.5 py-2.5 text-xs">
                <span className="font-medium text-slate-800 truncate">{c.title}</span>
                <button
                  type="button"
                  onClick={() => deleteConv(c.id)}
                  className="text-red-600 hover:text-red-800 p-1 cursor-pointer"
                  aria-label="Delete conversation"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Saved Recommendations */}
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <Bookmark className="w-4 h-4 text-green-700" />
          {hi ? 'सहेजी गई सिफारिशें' : 'Saved Recommendations'}
        </h2>
        {savedRecs.length === 0 ? (
          <p className="text-xs text-slate-500">No saved recommendations yet.</p>
        ) : (
          <div className="space-y-2">
            {savedRecs.map((r) => (
              <div key={r.id} className="flex items-start justify-between gap-2 bg-stone-50 rounded-xl px-3.5 py-2.5 text-xs">
                <div>
                  <div className="font-bold text-slate-900">{r.title} ({r.crop})</div>
                  <div className="text-slate-600">{r.what_to_do}</div>
                </div>
                <button
                  type="button"
                  onClick={() => deleteRec(r.id)}
                  className="text-red-600 hover:text-red-800 p-1 cursor-pointer"
                  aria-label="Delete recommendation"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Diagnosis History */}
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <History className="w-4 h-4 text-green-700" />
          {hi ? 'रोग जांच इतिहास' : 'Diagnosis History'}
        </h2>
        {diagnoses.length === 0 ? (
          <p className="text-xs text-slate-500">No crop diagnoses recorded yet.</p>
        ) : (
          <div className="space-y-2">
            {diagnoses.map((d) => (
              <div key={d.id} className="bg-stone-50 rounded-xl px-3.5 py-2.5 text-xs flex justify-between gap-2">
                <span><strong>{d.crop}</strong> — {d.possible_problem}</span>
                <span className="text-slate-500 shrink-0">{new Date(d.created_at).toLocaleDateString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
