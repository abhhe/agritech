import { useState } from 'react';
import { Scale, Sparkles, Volume2 } from 'lucide-react';
import { BIHAR_DISTRICTS } from '../constants/bihar';
import { FormattedText } from '../components/FormattedText';
import { useApp } from '../context/useApp';
import { api } from '../services/api';

type ComparisonResult = Awaited<ReturnType<typeof api.compareMarkets>>;

export default function MarketComparison() {
  const { clientId, district, language, voiceEnabled, t } = useApp();
  const [originDistrict, setOriginDistrict] = useState(district || 'Patna');
  const [commodity, setCommodity] = useState('Paddy');
  const [grade, setGrade] = useState('All');
  const [quantityQtl, setQuantityQtl] = useState('20');
  const [includeSample, setIncludeSample] = useState(true);
  const [customTransportPerQtl, setCustomTransportPerQtl] = useState('');
  const [customHandlingPerQtl, setCustomHandlingPerQtl] = useState('');
  const [otherExpenses, setOtherExpenses] = useState('0');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ComparisonResult | null>(null);

  const [aiLoading, setAiLoading] = useState(false);
  const [advice, setAdvice] = useState<{
    advice: string;
    provider: string;
    is_fallback: boolean;
    disclaimer: string;
  } | null>(null);

  const runComparison = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setAdvice(null);
    const qty = parseFloat(quantityQtl);
    if (!qty || qty <= 0) {
      setError('Enter a valid quantity in quintals (> 0).');
      return;
    }
    setLoading(true);
    try {
      const res = await api.compareMarkets({
        client_id: clientId,
        state: 'Bihar',
        origin_district: originDistrict,
        commodity,
        grade,
        quantity_qtl: qty,
        include_sample: includeSample,
        custom_transport_per_qtl: customTransportPerQtl
          ? parseFloat(customTransportPerQtl)
          : null,
        custom_handling_per_qtl: customHandlingPerQtl
          ? parseFloat(customHandlingPerQtl)
          : null,
        other_expenses: parseFloat(otherExpenses) || 0,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Comparison failed.');
    } finally {
      setLoading(false);
    }
  };

  const fetchAiExplanation = async () => {
    if (!result || !result.ranked_options.length) return;
    setAiLoading(true);
    try {
      const res = await api.getAiMarketAdvice({
        comparison_id: result.comparison_id,
        client_id: clientId,
        commodity: result.commodity,
        grade: result.grade,
        quantity_qtl: result.quantity_qtl,
        origin_district: result.origin_district,
        language,
        ranked_options: result.ranked_options,
      });
      setAdvice(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'AI Advisor unavailable.');
    } finally {
      setAiLoading(false);
    }
  };

  const speakAdvice = () => {
    if (!advice || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(advice.advice);
    utter.lang = language === 'te' ? 'te-IN' : language === 'hi' ? 'hi-IN' : 'en-IN';
    window.speechSynthesis.speak(utter);
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Scale className="w-6 h-6 text-green-700" />
            {t.nav.compare}
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            Compare markets and verified buyers by deterministic Net Realization after transport, handling, and mandi charges.
          </p>
        </div>

        <form onSubmit={runComparison} className="space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <div>
              <label htmlFor="cmp-district" className="block text-xs font-bold text-slate-700 mb-1">
                Origin District
              </label>
              <select
                id="cmp-district"
                value={originDistrict}
                onChange={(e) => setOriginDistrict(e.target.value)}
                className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              >
                {BIHAR_DISTRICTS.map((d) => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="cmp-crop" className="block text-xs font-bold text-slate-700 mb-1">
                Commodity
              </label>
              <select
                id="cmp-crop"
                value={commodity}
                onChange={(e) => setCommodity(e.target.value)}
                className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              >
                {['Paddy', 'Wheat', 'Maize', 'Litchi', 'Potato', 'Mustard'].map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="cmp-grade" className="block text-xs font-bold text-slate-700 mb-1">
                Grade
              </label>
              <select
                id="cmp-grade"
                value={grade}
                onChange={(e) => setGrade(e.target.value)}
                className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              >
                <option value="All">All Grades</option>
                <option value="FAQ">FAQ</option>
                <option value="Grade A">Grade A</option>
                <option value="Grade B">Grade B</option>
              </select>
            </div>
            <div>
              <label htmlFor="cmp-qty" className="block text-xs font-bold text-slate-700 mb-1">
                Quantity (Quintals)
              </label>
              <input
                id="cmp-qty"
                type="number"
                min="0.5"
                step="0.5"
                value={quantityQtl}
                onChange={(e) => setQuantityQtl(e.target.value)}
                className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label htmlFor="cmp-tr" className="block text-xs font-semibold text-slate-600 mb-1">
                Transport Override (₹/qtl, optional)
              </label>
              <input
                id="cmp-tr"
                type="number"
                min="0"
                placeholder="Auto estimate if blank"
                value={customTransportPerQtl}
                onChange={(e) => setCustomTransportPerQtl(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              />
            </div>
            <div>
              <label htmlFor="cmp-hd" className="block text-xs font-semibold text-slate-600 mb-1">
                Handling Override (₹/qtl, optional)
              </label>
              <input
                id="cmp-hd"
                type="number"
                min="0"
                placeholder="Default ~₹25/qtl"
                value={customHandlingPerQtl}
                onChange={(e) => setCustomHandlingPerQtl(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              />
            </div>
            <div>
              <label htmlFor="cmp-oth" className="block text-xs font-semibold text-slate-600 mb-1">
                Other Expenses (Total ₹)
              </label>
              <input
                id="cmp-oth"
                type="number"
                min="0"
                value={otherExpenses}
                onChange={(e) => setOtherExpenses(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-stone-300 bg-white text-sm"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
            <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={includeSample}
                onChange={(e) => setIncludeSample(e.target.checked)}
                className="w-4 h-4 accent-green-700"
              />
              Include Sample Demo Data when live AGMARKNET is unavailable
            </label>
            <button
              type="submit"
              disabled={loading}
              className="h-11 px-5 rounded-xl bg-green-700 text-white text-sm font-bold hover:bg-green-800 disabled:opacity-50 cursor-pointer"
            >
              {loading ? t.common.loading : 'Calculate & Compare Net Return'}
            </button>
          </div>
        </form>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-xl p-4 text-sm font-medium">
          {error}
        </div>
      )}

      {result && !result.available && (
        <div className="bg-white rounded-2xl border border-stone-200 p-6 text-sm text-slate-700">
          {result.notice || 'No matching market records found.'}
        </div>
      )}

      {result && result.available && (
        <div className="space-y-4">
          {result.contains_sample_data && (
            <div className="bg-amber-50 border border-amber-200 text-amber-900 rounded-xl px-4 py-2.5 text-xs font-bold">
              DEMO DATA NOTICE: Comparison includes sample demonstration prices (not live AGMARKNET records).
            </div>
          )}

          {result.headline_vs_net_note && (
            <div className="bg-blue-50 border border-blue-200 text-blue-900 rounded-xl px-4 py-3 text-sm font-semibold">
              {result.headline_vs_net_note}
            </div>
          )}

          <div className="space-y-3">
            {result.ranked_options.map((opt) => (
              <div
                key={`${opt.market_name}-${opt.rank}`}
                className={`bg-white rounded-2xl border p-5 space-y-3 ${
                  opt.rank === 1 ? 'border-green-600 ring-1 ring-green-600/20' : 'border-stone-200'
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-green-100 text-green-800">
                        Rank #{opt.rank}
                      </span>
                      {opt.is_verified_buyer && (
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
                          Verified Buyer
                        </span>
                      )}
                      {opt.is_sample && (
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-900">
                          Sample Demo
                        </span>
                      )}
                    </div>
                    <h2 className="text-lg font-bold text-slate-900 mt-1">
                      {opt.market_name} — {opt.district}
                    </h2>
                    <div className="text-xs text-slate-500">
                      {opt.commodity} ({opt.grade}) • {opt.price_date} • {opt.source}
                    </div>
                  </div>

                  <div className="text-left sm:text-right">
                    <div className="text-xs font-semibold text-slate-500">Estimated Net Realization</div>
                    <div className="text-2xl font-bold text-green-800">
                      ₹{opt.calculation.net_realization.toLocaleString('en-IN')}
                    </div>
                    <div className="text-xs font-semibold text-slate-600">
                      ₹{opt.calculation.net_per_quintal.toLocaleString('en-IN')}/qtl • Price ₹{opt.calculation.modal_price_per_qtl}/qtl
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 pt-2 border-t border-stone-100 text-xs">
                  <div>
                    <span className="text-slate-500 block">Gross Value</span>
                    <strong className="text-slate-900">₹{opt.calculation.gross_value.toLocaleString('en-IN')}</strong>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Transport</span>
                    <strong className="text-slate-900">-₹{opt.calculation.transport_cost.toLocaleString('en-IN')}</strong>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Handling</span>
                    <strong className="text-slate-900">-₹{opt.calculation.handling_cost.toLocaleString('en-IN')}</strong>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Mandi Charges</span>
                    <strong className="text-slate-900">-₹{opt.calculation.market_charges.toLocaleString('en-IN')}</strong>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Cost / Quintal</span>
                    <strong className="text-slate-900">₹{opt.calculation.cost_per_quintal.toLocaleString('en-IN')}</strong>
                  </div>
                </div>
                <div className="text-[11px] text-slate-500">
                  Transport basis: {opt.calculation.transport_source}
                </div>
              </div>
            ))}
          </div>

          <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-green-700" />
                  Gemini AI Market Advisor
                </h2>
                <p className="text-xs text-slate-500">
                  Explains the deterministic comparison above in your selected language without inventing prices.
                </p>
              </div>
              <div className="flex items-center gap-2">
                {advice && voiceEnabled && (
                  <button
                    type="button"
                    onClick={speakAdvice}
                    className="h-10 px-3 rounded-xl border border-stone-300 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <Volume2 className="w-4 h-4" />
                    Listen
                  </button>
                )}
                <button
                  type="button"
                  disabled={aiLoading}
                  onClick={fetchAiExplanation}
                  className="h-10 px-4 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 disabled:opacity-50 cursor-pointer"
                >
                  {aiLoading ? t.common.loading : 'Explain With AI'}
                </button>
              </div>
            </div>

            {advice && (
              <div className="bg-stone-50 border border-stone-200 rounded-xl p-4 space-y-2 text-sm">
                <div className="text-[11px] font-bold text-amber-800">
                  {advice.is_fallback ? 'Deterministic Reference Summary' : `Gemini AI (${advice.provider})`}
                </div>
                <FormattedText text={advice.advice} />
                <div className="text-[11px] text-slate-500 pt-1 border-t border-stone-200">
                  {advice.disclaimer}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
