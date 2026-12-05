import { useEffect, useState } from 'react';
import { ExternalLink, Landmark, Search } from 'lucide-react';
import { useApp } from '../context/useApp';
import { api, type SchemeItem } from '../services/api';

const CATEGORIES = ['All', 'State Subsidy', 'Income Support', 'Soil Health', 'Crop Protection'];

export default function Schemes() {
  const { language, t } = useApp();
  const hi = language !== 'en';

  const [category, setCategory] = useState('All');
  const [query, setQuery] = useState('');
  const [schemes, setSchemes] = useState<SchemeItem[]>([]);
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .getSchemes(category, query)
      .then((res) => {
        if (active) {
          setSchemes(res.items);
          setNotice(res.notice);
        }
      })
      .catch(() => undefined)
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [category, query]);

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
              <Landmark className="w-6 h-6 text-green-700" />
              {t.nav.schemes}
            </h1>
            <p className="text-sm text-slate-600 mt-0.5">
              {hi
                ? 'बिहार व केंद्र सरकार की कृषि योजनाओं की पात्रता, लाभ, दस्तावेज और आवेदन प्रक्रिया।'
                : 'Verified official portals, eligibility, benefits, documents, and application steps.'}
            </p>
          </div>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            aria-label="Scheme Category"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm font-semibold"
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t.common.search}
            className="w-full h-11 pl-10 pr-4 rounded-xl border border-stone-300 bg-white text-sm"
          />
        </div>

        {notice && (
          <p className="text-xs text-slate-500">{notice}</p>
        )}
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : schemes.length === 0 ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {hi ? 'कोई योजना नहीं मिली।' : 'No matching schemes found.'}
        </div>
      ) : (
        <div className="space-y-4">
          {schemes.map((s) => (
            <div key={s.id} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
              <div className="flex items-start justify-between gap-2 flex-wrap">
                <div>
                  <span className="text-[11px] font-bold uppercase text-green-700">{s.category}</span>
                  <h2 className="text-lg font-bold text-slate-900">{hi ? s.name_hi : s.name}</h2>
                </div>
                <span className="text-xs text-slate-500">
                  {hi ? 'सत्यापित:' : 'Verified:'} {s.last_verified}
                </span>
              </div>

              <p className="text-sm text-slate-700">{hi ? s.description_hi : s.description}</p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs sm:text-sm">
                <div className="bg-green-50 border border-green-200 rounded-xl p-3">
                  <strong className="text-green-900">{hi ? 'पात्रता:' : 'Eligibility:'}</strong>{' '}
                  <span className="text-slate-700">{hi ? s.eligibility_hi : s.eligibility}</span>
                </div>
                <div className="bg-stone-50 border border-stone-200 rounded-xl p-3">
                  <strong className="text-slate-900">{hi ? 'लाभ:' : 'Benefits:'}</strong>{' '}
                  <span className="text-slate-700">{hi ? s.benefits_hi : s.benefits}</span>
                </div>
              </div>

              <div>
                <div className="text-xs font-bold text-slate-700 mb-1">
                  {hi ? 'आवश्यक दस्तावेज:' : 'Required Documents:'}
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {s.required_documents.map((doc) => (
                    <span key={doc} className="text-xs px-2.5 py-1 rounded-lg bg-stone-100 text-slate-700">
                      {doc}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-xs font-bold text-slate-700 mb-1">
                  {hi ? 'आवेदन प्रक्रिया:' : 'Application Steps:'}
                </div>
                <ol className="list-decimal pl-5 text-xs text-slate-600 space-y-1">
                  {(hi ? s.application_steps_hi : s.application_steps).map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ol>
              </div>

              <a
                href={s.official_website}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 text-sm font-bold text-green-700 hover:underline pt-1"
              >
                <span>{hi ? 'आधिकारिक वेबसाइट खोलें' : 'Visit Official Website'}</span>
                <ExternalLink className="w-4 h-4" />
              </a>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
