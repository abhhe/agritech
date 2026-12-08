import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { IndianRupee, RefreshCw } from 'lucide-react';
import { BIHAR_DISTRICTS } from '../constants/bihar';
import { FormattedText } from '../components/FormattedText';
import { useApp } from '../context/useApp';
import { api, type MarketPricesResponse } from '../services/api';
import { cacheMarket, getCachedMarket } from '../services/db';

const CROPS = ['All', 'Paddy', 'Wheat', 'Maize', 'Potato', 'Litchi', 'Mustard'];

export default function MandiPrices() {
  const { language, isOnline, t } = useApp();
  const hi = language !== 'en';

  const [stateName] = useState('Bihar');
  const [district, setDistrict] = useState('All');
  const [market, setMarket] = useState('All');
  const [crop, setCrop] = useState('All');
  const [grade, setGrade] = useState('All');
  const [includeSample, setIncludeSample] = useState(true);

  const [data, setData] = useState<MarketPricesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [sellingGuidance, setSellingGuidance] = useState<{
    guidance: string;
    provider: string;
    is_fallback: boolean;
  } | null>(null);
  const [loadingGuidance, setLoadingGuidance] = useState(false);

  const loadPrices = async (sampleFlag = includeSample) => {
    setLoading(true);
    const cacheKey = `${stateName}:${district}:${market}:${crop}:${grade}:${sampleFlag}`;
    if (isOnline) {
      try {
        const res = await api.getMarketPrices({
          state: stateName,
          district,
          market,
          crop,
          grade,
          include_sample: sampleFlag,
        });
        setData(res);
        if (res.available) await cacheMarket(cacheKey, res);
        setLoading(false);
        return;
      } catch {
        // fallback
      }
    }
    const cached = await getCachedMarket<MarketPricesResponse>(cacheKey);
    setData(
      cached || {
        available: false,
        is_sample: false,
        items: [],
        source: 'Offline / Unavailable',
        error_message: hi
          ? 'मंडी भाव अभी उपलब्ध नहीं हैं। इंटरनेट से जुड़कर पुनः प्रयास करें।'
          : 'Live mandi data is unavailable. Connect to the internet and retry.',
      }
    );
    setLoading(false);
  };

  useEffect(() => {
    let active = true;
    const cacheKey = `${stateName}:${district}:${market}:${crop}:${grade}:${includeSample}`;
    (async () => {
      if (isOnline) {
        try {
          const res = await api.getMarketPrices({
            state: stateName,
            district,
            market,
            crop,
            grade,
            include_sample: includeSample,
          });
          if (active) setData(res);
          if (res.available) await cacheMarket(cacheKey, res);
          if (active) setLoading(false);
          return;
        } catch {
          // fallback
        }
      }
      const cached = await getCachedMarket<MarketPricesResponse>(cacheKey);
      if (active) {
        setData(
          cached || {
            available: false,
            is_sample: false,
            items: [],
            source: 'Offline / Unavailable',
            error_message: hi
              ? 'मंडी भाव अभी उपलब्ध नहीं हैं। इंटरनेट से जुड़कर पुनः प्रयास करें।'
              : 'Live mandi data is unavailable. Connect to the internet and retry.',
          }
        );
        setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [stateName, district, market, crop, grade, includeSample, isOnline, hi]);

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
              <IndianRupee className="w-6 h-6 text-green-700" />
              {t.nav.markets}
            </h1>
            <p className="text-sm text-slate-600 mt-0.5">
              {hi
                ? 'राज्य, जिला, मंडी और फसल चुनकर मंडी भाव देखें (AGMARKNET एकीकरण)।'
                : 'Filter by state, district, market, and crop to view verified mandi prices.'}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => loadPrices(includeSample)}
              className="h-10 px-4 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 cursor-pointer"
            >
              {hi ? 'खोजें' : 'Search'}
            </button>
            <button
              type="button"
              onClick={() => loadPrices(includeSample)}
              className="h-10 px-3 rounded-xl border border-stone-300 bg-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>{t.common.retry}</span>
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          <select value={stateName} disabled aria-label="State" className="h-11 px-3 rounded-xl border border-stone-300 bg-stone-50 text-sm">
            <option value="Bihar">Bihar</option>
          </select>

          <select
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            aria-label="District"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          >
            <option value="All">{hi ? 'सभी जिले' : 'All Districts'}</option>
            {BIHAR_DISTRICTS.map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>

          <select
            value={market}
            onChange={(e) => setMarket(e.target.value)}
            aria-label="Market"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          >
            <option value="All">{hi ? 'सभी मंडियां' : 'All Markets'}</option>
            <option value="Sasaram">Sasaram</option>
            <option value="Patna">Patna</option>
            <option value="Gulabbagh">Gulabbagh</option>
            <option value="Muzaffarpur">Muzaffarpur</option>
          </select>

          <select
            value={crop}
            onChange={(e) => setCrop(e.target.value)}
            aria-label="Crop"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          >
            {CROPS.map((c) => (
              <option key={c} value={c}>{c === 'All' ? (hi ? 'सभी फसलें' : 'All Crops') : c}</option>
            ))}
          </select>

          <select
            value={grade}
            onChange={(e) => setGrade(e.target.value)}
            aria-label="Grade"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          >
            <option value="All">All Grades</option>
            <option value="FAQ">FAQ</option>
            <option value="Grade A">Grade A</option>
            <option value="Grade B">Grade B</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : data && data.available && data.items.length > 0 ? (
        <div className="space-y-3">
          {data.is_sample && (
            <div className="bg-amber-50 border border-amber-200 text-amber-900 rounded-xl px-4 py-2.5 text-xs font-bold flex items-center justify-between gap-2">
              <span>DEMO MODE ONLY: Sample demonstration prices shown (Not live AGMARKNET data).</span>
              <button
                type="button"
                onClick={() => setIncludeSample(false)}
                className="underline cursor-pointer"
              >
                Hide Demo Data
              </button>
            </div>
          )}

          {data.items.map((item, idx) => (
            <div
              key={`${item.market_name}-${item.commodity}-${idx}`}
              className="bg-white rounded-2xl border border-stone-200 p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
            >
              <div>
                <div className="font-bold text-base text-slate-900">
                  {hi ? item.commodity_hi : item.commodity} ({item.grade || 'Not Specified'}) — {item.district}, {item.state}
                </div>
                <div className="text-sm text-slate-600">{item.market_name}</div>
                <div className="text-xs text-slate-500 mt-1 flex flex-wrap items-center gap-3">
                  <span>{item.price_date} • {item.source}</span>
                  <Link to="/compare" className="text-green-700 font-bold hover:underline">
                    Calculate Net Return →
                  </Link>
                </div>
              </div>

              <div className="bg-green-50 border border-green-200 rounded-xl px-4 py-2.5 sm:text-right">
                <div className="text-xs font-semibold text-green-800">
                  Modal ({item.unit})
                </div>
                <div className="text-2xl font-bold text-green-900">₹{item.modal_price}</div>
                <div className="text-xs text-slate-600">
                  Min ₹{item.min_price} – Max ₹{item.max_price}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-stone-200 p-6 space-y-3">
          <div className="font-bold text-slate-900">
            {hi ? 'लाइव मंडी भाव उपलब्ध नहीं हैं' : 'Live Mandi Prices Unavailable'}
          </div>
          <p className="text-sm text-slate-600">
            {data?.error_message ||
              'No live AGMARKNET records available for this selection.'}
          </p>
          <div className="flex flex-wrap gap-2 pt-1">
            <button
              type="button"
              onClick={() => loadPrices(false)}
              className="px-4 h-10 rounded-xl bg-green-700 text-white text-xs font-bold cursor-pointer"
            >
              {t.common.retry}
            </button>
            <button
              type="button"
              onClick={() => setIncludeSample(true)}
              className="px-4 h-10 rounded-xl border border-amber-300 bg-amber-50 text-amber-900 text-xs font-bold cursor-pointer"
            >
              {hi ? 'डेमो सैंपल डेटा दिखाएं' : 'Show Sample Demo Data'}
            </button>
          </div>
        </div>
      )}

      {/* Gemini / Reference Selling Guidance (never invents live prices) */}
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-base font-bold text-slate-900">
              {hi ? 'AI बिक्री एवं मंडी मार्गदर्शन' : 'AI Selling & Marketing Guidance'}
            </h2>
            <p className="text-xs text-slate-500">
              {hi
                ? 'PACS, FPO, ग्रेडिंग और नमी से जुड़ी सलाह (लाइव कीमतें केवल AGMARKNET से आती हैं)।'
                : 'Get Gemini / reference advice on PACS MSP, FPOs, grading & storage (live prices require AGMARKNET).'}
            </p>
          </div>
          <button
            type="button"
            disabled={loadingGuidance}
            onClick={async () => {
              setLoadingGuidance(true);
              try {
                const res = await api.getMarketSellingGuidance({ district, crop, language });
                setSellingGuidance(res);
              } finally {
                setLoadingGuidance(false);
              }
            }}
            className="px-4 h-10 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 disabled:opacity-50 cursor-pointer"
          >
            {loadingGuidance
              ? t.common.loading
              : hi
                ? 'बिक्री सलाह पाएं'
                : 'Get AI Selling Guidance'}
          </button>
        </div>

        {sellingGuidance && (
          <div className="bg-stone-50 border border-stone-200 rounded-xl p-4 text-sm text-slate-800 space-y-2">
            <div className="text-[11px] font-bold text-amber-800">
              {sellingGuidance.is_fallback ? 'Reference Fallback' : `Gemini AI (${sellingGuidance.provider})`}
            </div>
            <FormattedText text={sellingGuidance.guidance} />
          </div>
        )}
      </div>
    </div>
  );
}
