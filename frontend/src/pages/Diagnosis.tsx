import React, { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, Camera, CheckCircle2, History, X } from 'lucide-react';
import { useApp } from '../context/useApp';
import { api, type DiagnosisHistoryItem, type DiagnosisResponse } from '../services/api';

const CROPS = ['Paddy', 'Wheat', 'Maize', 'Tomato', 'Potato', 'Litchi'];

export default function Diagnosis() {
  const { clientId, language, isOnline, t } = useApp();
  const hi = language !== 'en';

  const [crop, setCrop] = useState('Paddy');
  const [growthStage, setGrowthStage] = useState('Vegetative / Tillering');
  const [symptoms, setSymptoms] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DiagnosisResponse | null>(null);
  const [history, setHistory] = useState<DiagnosisHistoryItem[]>([]);

  const loadHistory = useCallback(() => {
    if (!isOnline) return;
    api.getDiagnosisHistory(clientId).then(setHistory).catch(() => undefined);
  }, [clientId, isOnline]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setResult(null);
    setError(null);
    setPreview(URL.createObjectURL(f));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    if (!isOnline) {
      setError(hi ? 'फोटो जांच के लिए इंटरनेट आवश्यक है।' : 'Internet is required to upload and analyze a photo.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await api.analyzeDiagnosis({
        crop,
        symptoms,
        growthStage,
        clientId,
        file,
      });
      setResult(res);
      loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Diagnosis failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <Camera className="w-6 h-6 text-green-700" />
          {t.nav.diagnosis}
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          {hi
            ? 'फसल की फोटो, लक्षण और फसल की अवस्था भरकर प्रारंभिक मार्गदर्शन पाएं।'
            : 'Upload a crop photograph along with symptoms and growth stage for cautious assessment.'}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label htmlFor="diag-crop" className="block text-sm font-semibold text-slate-700 mb-1">
              {hi ? 'फसल चुनें' : 'Crop Type'}
            </label>
            <select
              id="diag-crop"
              value={crop}
              onChange={(e) => setCrop(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {CROPS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="diag-stage" className="block text-sm font-semibold text-slate-700 mb-1">
              {hi ? 'फसल की अवस्था / उम्र' : 'Crop Age / Growth Stage'}
            </label>
            <input
              id="diag-stage"
              type="text"
              value={growthStage}
              onChange={(e) => setGrowthStage(e.target.value)}
              placeholder="e.g. 35 days / Flowering"
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>
        </div>

        <div>
          <label htmlFor="diag-symptoms" className="block text-sm font-semibold text-slate-700 mb-1">
            {hi ? 'दिखने वाले लक्षण' : 'Visible Symptoms'}
          </label>
          <textarea
            id="diag-symptoms"
            rows={2}
            value={symptoms}
            onChange={(e) => setSymptoms(e.target.value)}
            placeholder={
              hi
                ? 'जैसे: पत्तियों पर पीले या भूरे धब्बे, किनारों का सूखना...'
                : 'e.g. Yellowing lower leaves, brown spots on leaf margins...'
            }
            className="w-full p-3 rounded-xl border border-stone-300 bg-white text-sm"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label className="flex flex-col items-center justify-center border-2 border-dashed border-stone-300 rounded-xl p-5 bg-stone-50 hover:bg-green-50/40 cursor-pointer text-center">
            <Camera className="w-7 h-7 text-green-700 mb-1.5" />
            <span className="text-sm font-semibold text-slate-800">
              {hi ? 'फोटो अपलोड करें' : 'Upload Crop Photo'}
            </span>
            <input type="file" accept="image/*" onChange={handleFile} className="hidden" />
          </label>

          <label className="flex flex-col items-center justify-center border-2 border-dashed border-stone-300 rounded-xl p-5 bg-stone-50 hover:bg-green-50/40 cursor-pointer text-center">
            <Camera className="w-7 h-7 text-green-700 mb-1.5" />
            <span className="text-sm font-semibold text-slate-800">
              {hi ? 'कैमरा से फोटो लें' : 'Capture with Camera'}
            </span>
            <input type="file" accept="image/*" capture="environment" onChange={handleFile} className="hidden" />
          </label>
        </div>

        {preview && (
          <div className="relative rounded-xl border border-stone-200 overflow-hidden max-h-64 flex justify-center bg-stone-50 p-2">
            <img src={preview} alt="Uploaded crop preview" className="max-h-60 object-contain" />
            <button
              type="button"
              onClick={() => {
                if (preview) URL.revokeObjectURL(preview);
                setFile(null);
                setPreview(null);
                setResult(null);
                setError(null);
              }}
              className="absolute top-2 right-2 inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white/95 border border-stone-300 text-xs font-bold text-slate-800 hover:bg-red-50 hover:text-red-700 cursor-pointer shadow-xs"
            >
              <X className="w-3.5 h-3.5" />
              <span>{hi ? 'फोटो हटाएं' : 'Remove Image'}</span>
            </button>
          </div>
        )}

        {error && (
          <div role="alert" aria-live="polite" className="bg-red-50 border border-red-200 text-red-800 rounded-xl px-4 py-2.5 text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={!file || loading}
          className="w-full sm:w-auto px-6 h-12 rounded-xl bg-green-700 text-white font-bold text-sm hover:bg-green-800 disabled:opacity-50 cursor-pointer"
        >
          {loading ? t.common.loading : hi ? 'जांच के लिए भेजें' : 'Submit for Analysis'}
        </button>
      </form>

      {result && (
        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
          <div className="flex items-start justify-between gap-2 flex-wrap">
            <h2 className="text-lg font-bold text-slate-900">{result.possible_problem}</h2>
            <span
              className={`px-3 py-1 rounded-full text-xs font-bold ${
                result.is_multimodal_ai
                  ? 'bg-green-100 text-green-800'
                  : 'bg-amber-100 text-amber-900'
              }`}
            >
              {result.is_multimodal_ai ? `AI: ${result.provider}` : 'No Live CV Model Active'}
            </span>
          </div>

          <div className="bg-stone-50 rounded-xl p-3.5 text-sm text-slate-700">
            <strong>{hi ? 'विश्वास / अनिश्चितता:' : 'Confidence / Uncertainty:'}</strong>{' '}
            {result.confidence_or_uncertainty}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <h3 className="font-bold text-slate-900 mb-1">
                {hi ? 'सहायक लक्षण' : 'Supporting Symptoms'}
              </h3>
              <ul className="list-disc pl-5 text-slate-700 space-y-1">
                {result.supporting_symptoms.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="font-bold text-slate-900 mb-1">
                {hi ? 'अन्य संभावित कारण' : 'Possible Alternative Causes'}
              </h3>
              <ul className="list-disc pl-5 text-slate-700 space-y-1">
                {result.alternative_causes.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="font-bold text-slate-900 mb-1">
                {hi ? 'तुरंत सुरक्षित कदम' : 'Immediate Safe Actions'}
              </h3>
              <ul className="space-y-1 text-slate-700">
                {result.immediate_safe_actions.map((a) => (
                  <li key={a} className="flex items-start gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-green-700 shrink-0 mt-0.5" />
                    <span>{a}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="font-bold text-slate-900 mb-1">
                {hi ? 'बचाव के उपाय' : 'Prevention Recommendations'}
              </h3>
              <ul className="list-disc pl-5 text-slate-700 space-y-1">
                {result.prevention_recommendations.map((p) => (
                  <li key={p}>{p}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="bg-amber-50 border border-amber-200 rounded-xl p-3.5 text-xs text-amber-900 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
            <div>
              <strong>
                {result.expert_confirmation_needed
                  ? hi
                    ? 'विशेषज्ञ पुष्टि आवश्यक है: '
                    : 'Expert Confirmation Needed: '
                  : ''}
              </strong>
              {result.disclaimer}
            </div>
          </div>
        </div>
      )}

      {history.length > 0 && (
        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-2.5">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <History className="w-4 h-4 text-green-700" />
            {hi ? 'पिछली जांच इतिहास' : 'Diagnosis History'}
          </h2>
          {history.map((h) => (
            <div key={h.id} className="text-xs bg-stone-50 rounded-xl px-3.5 py-2.5 flex justify-between gap-2">
              <span>
                <strong>{h.crop}</strong> — {h.possible_problem}
              </span>
              <span className="text-slate-500 shrink-0">
                {new Date(h.created_at).toLocaleDateString()}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
