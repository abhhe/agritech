import React, { useState } from 'react';
import { Bookmark, Check, Wheat } from 'lucide-react';
import {
  BIHAR_DISTRICTS,
  BIHAR_SOIL_TYPES,
  IRRIGATION_SOURCES,
} from '../constants/bihar';
import { useApp } from '../context/useApp';
import { api, type RecommendationCard, type SmartRecommendationResponse } from '../services/api';
import { enqueueSync } from '../services/db';

export default function Recommendations() {
  const {
    clientId,
    district,
    village,
    soilType,
    irrigationAvailable,
    landAreaAcres,
    language,
    isOnline,
    t,
  } = useApp();
  const hi = language !== 'en';

  const [formDistrict, setFormDistrict] = useState(district);
  const [formVillage, setFormVillage] = useState(village);
  const [crop, setCrop] = useState('Paddy');
  const [variety, setVariety] = useState('');
  const [sowingDate, setSowingDate] = useState('');
  const [growthStage, setGrowthStage] = useState('Vegetative / Tillering');
  const [formSoil, setFormSoil] = useState(soilType);
  const [formIrrigation, setFormIrrigation] = useState(irrigationAvailable);
  const [area, setArea] = useState(String(landAreaAcres));
  const [concerns, setConcerns] = useState('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SmartRecommendationResponse | null>(null);
  const [savedTitles, setSavedTitles] = useState<Record<string, boolean>>({});

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await api.generateRecommendations({
        client_id: clientId,
        district: formDistrict,
        village: formVillage,
        crop,
        variety,
        sowing_date: sowingDate,
        growth_stage: growthStage,
        soil_type: formSoil,
        irrigation_available: formIrrigation,
        land_area_acres: area ? parseFloat(area) : null,
        concerns,
        language,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to generate recommendations.');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (card: RecommendationCard) => {
    const payload = {
      client_id: clientId,
      district: formDistrict,
      crop,
      season: 'Current',
      category: card.category,
      title: card.title,
      what_to_do: card.what_to_do,
      why_it_matters: card.why_it_matters,
      when_to_do: card.when_to_do,
      precautions: card.precautions,
      data_source: card.data_source,
      confidence_note: card.confidence_note,
    };
    if (isOnline) {
      try {
        await api.saveRecommendation(payload);
      } catch {
        await enqueueSync('recommendation', payload);
      }
    } else {
      await enqueueSync('recommendation', payload);
    }
    setSavedTitles((prev) => ({ ...prev, [card.title]: true }));
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <Wheat className="w-6 h-6 text-green-700" />
          {t.nav.recommendations}
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          {hi
            ? 'खेत, मिट्टी, बुवाई तारीख और सिंचाई के आधार पर 6-चरणीय खेती सलाह।'
            : 'Context-aware guidance for irrigation, sowing, crop care, nutrients, weather, and harvest.'}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label htmlFor="rec-district" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'जिला' : 'District'}
            </label>
            <select
              id="rec-district"
              value={formDistrict}
              onChange={(e) => setFormDistrict(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {BIHAR_DISTRICTS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="rec-village" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'गाँव / प्रखंड' : 'Village / Block'}
            </label>
            <input
              id="rec-village"
              type="text"
              value={formVillage}
              onChange={(e) => setFormVillage(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>

          <div>
            <label htmlFor="rec-crop" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'फसल' : 'Crop'}
            </label>
            <select
              id="rec-crop"
              value={crop}
              onChange={(e) => setCrop(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              <option value="Paddy">Paddy (धान)</option>
              <option value="Wheat">Wheat (गेहूं)</option>
              <option value="Maize">Maize (मक्का)</option>
              <option value="Gram / Masoor">Gram / Masoor (दलहन)</option>
              <option value="Litchi">Litchi (लीची)</option>
              <option value="Vegetables">Vegetables (सब्जियां)</option>
            </select>
          </div>

          <div>
            <label htmlFor="rec-variety" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'किस्म (यदि ज्ञात हो)' : 'Variety (Optional)'}
            </label>
            <input
              id="rec-variety"
              type="text"
              value={variety}
              onChange={(e) => setVariety(e.target.value)}
              placeholder="e.g. Swarna Sub-1 / HD-2967"
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>

          <div>
            <label htmlFor="rec-sowing-date" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'बुवाई की तारीख' : 'Sowing Date'}
            </label>
            <input
              id="rec-sowing-date"
              type="date"
              value={sowingDate}
              onChange={(e) => setSowingDate(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>

          <div>
            <label htmlFor="rec-growth-stage" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'फसल की अवस्था' : 'Growth Stage'}
            </label>
            <input
              id="rec-growth-stage"
              type="text"
              value={growthStage}
              onChange={(e) => setGrowthStage(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>

          <div>
            <label htmlFor="rec-soil" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'मिट्टी का प्रकार' : 'Soil Type'}
            </label>
            <select
              id="rec-soil"
              value={formSoil}
              onChange={(e) => setFormSoil(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              <option value="">Unknown / Not Tested</option>
              {BIHAR_SOIL_TYPES.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="rec-irrigation" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'सिंचाई सुविधा' : 'Irrigation Available'}
            </label>
            <select
              id="rec-irrigation"
              value={formIrrigation}
              onChange={(e) => setFormIrrigation(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            >
              {IRRIGATION_SOURCES.map((ir) => (
                <option key={ir} value={ir}>{ir}</option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="rec-area" className="block text-xs font-semibold text-slate-700 mb-1">
              {hi ? 'क्षेत्रफल (एकड़)' : 'Land Area (Acres)'}
            </label>
            <input
              id="rec-area"
              type="number"
              step="0.5"
              min="0.1"
              value={area}
              onChange={(e) => setArea(e.target.value)}
              className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
            />
          </div>
        </div>

        <div>
          <label htmlFor="rec-concerns" className="block text-xs font-semibold text-slate-700 mb-1">
            {hi ? 'मुख्य चिंता / समस्या' : 'Farming Concerns'}
          </label>
          <input
            id="rec-concerns"
            type="text"
            value={concerns}
            onChange={(e) => setConcerns(e.target.value)}
            placeholder={hi ? 'जैसे: कम बारिश, पत्तियों का पीलापन...' : 'e.g. Dry spell, leaf yellowing...'}
            className="w-full h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm"
          />
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-800 rounded-xl px-4 py-2 text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="px-6 h-12 rounded-xl bg-green-700 text-white font-bold text-sm hover:bg-green-800 disabled:opacity-50 cursor-pointer"
        >
          {loading ? t.common.loading : hi ? 'सलाह तैयार करें' : 'Generate Recommendations'}
        </button>
      </form>

      {result && (
        <div className="space-y-4">
          <div className="bg-green-50 border border-green-200 rounded-2xl p-4 text-sm text-green-950 font-medium">
            {result.agro_zone_note}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.recommendations.map((card) => (
              <div
                key={card.category}
                className="bg-white rounded-2xl border border-stone-200 p-5 space-y-2.5 text-sm"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-bold uppercase text-green-700">
                      {card.category}
                    </span>
                    <h3 className="text-base font-bold text-slate-900">{card.title}</h3>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleSave(card)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-stone-100 hover:bg-green-50 text-xs font-semibold text-slate-800 cursor-pointer"
                  >
                    {savedTitles[card.title] ? (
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

                <p><strong>{hi ? 'क्या करें:' : 'What to do:'}</strong> {card.what_to_do}</p>
                <p className="text-slate-600"><strong>{hi ? 'क्यों जरूरी है:' : 'Why it matters:'}</strong> {card.why_it_matters}</p>
                <p className="text-slate-600"><strong>{hi ? 'कब करें:' : 'When:'}</strong> {card.when_to_do}</p>
                <p className="text-amber-900 bg-amber-50 rounded-lg px-3 py-2 text-xs">
                  <strong>{hi ? 'सावधानी:' : 'Precautions:'}</strong> {card.precautions}
                </p>
                <div className="text-[11px] text-slate-500 pt-1">
                  Source: {card.data_source} • Confidence: {card.confidence_note}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
