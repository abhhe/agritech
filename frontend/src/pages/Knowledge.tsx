import { useEffect, useState } from 'react';
import { BookOpen, Bookmark, Check, Search } from 'lucide-react';
import { useApp } from '../context/useApp';
import { api, type KnowledgeArticle } from '../services/api';
import { cacheKnowledge, enqueueSync, getCachedKnowledge } from '../services/db';

const CATEGORIES = [
  'All',
  'Paddy',
  'Wheat',
  'Maize',
  'Pulses',
  'Vegetables',
  'Irrigation',
  'Soil health',
  'Crop protection',
  'Harvesting',
  'Storage',
];

export default function Knowledge() {
  const { clientId, language, isOnline, t } = useApp();
  const hi = language !== 'en';

  const [category, setCategory] = useState('All');
  const [query, setQuery] = useState('');
  const [articles, setArticles] = useState<KnowledgeArticle[]>([]);
  const [loading, setLoading] = useState(true);
  const [savedIds, setSavedIds] = useState<Record<string, boolean>>({});

  useEffect(() => {
    let active = true;
    const cacheKey = `${category}:${query}`;

    const load = async () => {
      if (isOnline) {
        try {
          const res = await api.getKnowledge(category, query);
          if (active) setArticles(res.items);
          await cacheKnowledge(cacheKey, res.items);
          if (category === 'All' && !query) {
            await cacheKnowledge('All:', res.items);
          }
          return;
        } catch {
          // fallback
        }
      }
      const cached =
        (await getCachedKnowledge<KnowledgeArticle[]>(cacheKey)) ||
        (await getCachedKnowledge<KnowledgeArticle[]>('All:'));
      if (active && cached) setArticles(cached);
    };

    load().finally(() => {
      if (active) setLoading(false);
    });
    return () => {
      active = false;
    };
  }, [category, query, isOnline]);

  const handleSave = async (article: KnowledgeArticle) => {
    const payload = {
      client_id: clientId,
      article_id: article.id,
      title: hi ? article.title_hi : article.title,
      category: article.category,
    };
    if (isOnline) {
      try {
        await api.saveArticle(payload);
      } catch {
        await enqueueSync('article', payload);
      }
    } else {
      await enqueueSync('article', payload);
    }
    setSavedIds((prev) => ({ ...prev, [article.id]: true }));
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-green-700" />
            {t.nav.knowledge}
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            {hi
              ? 'बिहार की फसलों, सिंचाई, मिट्टी स्वास्थ्य और भंडारण पर सत्यापित कृषि लेख।'
              : 'Searchable, verified agricultural guides tailored to Bihar farming.'}
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div className="relative sm:col-span-2">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={t.common.search}
              className="w-full h-11 pl-10 pr-4 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            aria-label="Knowledge Category"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm font-semibold"
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : articles.length === 0 ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {hi ? 'कोई लेख नहीं मिला।' : 'No articles found.'}
        </div>
      ) : (
        <div className="space-y-4">
          {articles.map((art) => (
            <article key={art.id} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
              <div className="flex items-start justify-between gap-2 flex-wrap">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] font-bold uppercase text-green-700">{art.category}</span>
                    {art.is_verified_guidance && (
                      <span className="text-[11px] px-2 py-0.5 rounded-full bg-green-100 text-green-800 font-semibold">
                        {hi ? 'सत्यापित मार्गदर्शन' : 'Verified Guidance'}
                      </span>
                    )}
                  </div>
                  <h2 className="text-lg font-bold text-slate-900 mt-1">
                    {hi ? art.title_hi : art.title}
                  </h2>
                </div>

                <button
                  type="button"
                  onClick={() => handleSave(art)}
                  className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-stone-100 hover:bg-green-50 text-xs font-semibold text-slate-800 cursor-pointer"
                >
                  {savedIds[art.id] ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-green-700" />
                      <span>{t.common.saved}</span>
                    </>
                  ) : (
                    <>
                      <Bookmark className="w-3.5 h-3.5" />
                      <span>{t.common.save}</span>
                    </>
                  )}
                </button>
              </div>

              <p className="text-sm text-slate-700">{hi ? art.summary_hi : art.summary}</p>

              <ol className="list-decimal pl-5 text-sm text-slate-700 space-y-1">
                {(hi ? art.steps_hi : art.steps).map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>

              <div className="bg-green-50 border border-green-200 rounded-xl px-3.5 py-2.5 text-xs text-green-950">
                <strong>Bihar Context:</strong> {hi ? art.bihar_note_hi : art.bihar_note}
              </div>

              <div className="flex items-center justify-between flex-wrap gap-2 text-xs text-slate-500 pt-1">
                <span>Source: {art.source}</span>
                <span>Related: {art.related_topics.join(', ')}</span>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
