import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Camera,
  CloudSun,
  MessageSquare,
  Wheat,
} from 'lucide-react';
import { BIHAR_DISTRICTS } from '../constants/bihar';
import { useApp } from '../context/useApp';
import { api, type WeatherResponse } from '../services/api';
import { cacheWeather, getCachedWeather } from '../services/db';

export default function Dashboard() {
  const {
    name,
    district,
    village,
    primaryCrop,
    soilType,
    irrigationAvailable,
    setDistrict,
    language,
    clientId,
    isOnline,
    t,
  } = useApp();
  const hi = language !== 'en';
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [loadingWeather, setLoadingWeather] = useState(true);
  const [recentConvCount, setRecentConvCount] = useState(0);
  const [savedRecCount, setSavedRecCount] = useState(0);
  const [marketSummary, setMarketSummary] = useState({
    produce_count: 0,
    open_requests: 0,
    pending_offers: 0,
    active_orders: 0,
  });

  useEffect(() => {
    let active = true;

    const load = async () => {
      if (isOnline) {
        try {
          const [w, convs, recs, dash] = await Promise.all([
            api.getWeather(district),
            api.listConversations(clientId),
            api.listSavedRecommendations(clientId),
            api.getFarmerDashboard(clientId).catch(() => ({
              produce_count: 0,
              open_requests: 0,
              pending_offers: 0,
              active_orders: 0,
            })),
          ]);
          if (active) {
            setWeather(w);
            setRecentConvCount(convs.length);
            setSavedRecCount(recs.length);
            setMarketSummary(dash);
          }
          if (w.available) {
            await cacheWeather(district, w);
          }
          return;
        } catch {
          // fallback
        }
      }
      const cached = await getCachedWeather<WeatherResponse>(district);
      if (active) setWeather(cached);
    };

    load().finally(() => {
      if (active) setLoadingWeather(false);
    });
    return () => {
      active = false;
    };
  }, [district, clientId, isOnline]);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 sm:p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            {hi ? `नमस्ते, ${name}!` : `Welcome, ${name}!`}
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            {hi
              ? 'आपका दैनिक खेती डैशबोर्ड — आवश्यक सेवाएं नीचे उपलब्ध हैं।'
              : 'Your daily farming dashboard — key tools and verified guides below.'}
          </p>
        </div>

        <select
          value={district}
          onChange={(e) => setDistrict(e.target.value)}
          aria-label="Select District"
          className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm font-semibold"
        >
          {BIHAR_DISTRICTS.map((d) => (
            <option key={d} value={d}>
              {d}, Bihar
            </option>
          ))}
        </select>
      </div>

      {/* MANDISETU Market & Selling Summary */}
      <section className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <Link to="/compare" className="bg-green-700 text-white rounded-2xl p-4 hover:bg-green-800">
          <div className="text-xs opacity-90">Quick Action</div>
          <div className="text-base font-bold mt-1">{t.nav.compare} →</div>
        </Link>
        <Link to="/orders" className="bg-white rounded-2xl border border-stone-200 p-4 hover:border-green-400">
          <div className="text-xs text-slate-500">Registered Produce</div>
          <div className="text-2xl font-bold text-slate-900 mt-0.5">{marketSummary.produce_count}</div>
        </Link>
        <Link to="/orders" className="bg-white rounded-2xl border border-stone-200 p-4 hover:border-green-400">
          <div className="text-xs text-slate-500">Open Requests / Offers</div>
          <div className="text-2xl font-bold text-slate-900 mt-0.5">
            {marketSummary.open_requests} / {marketSummary.pending_offers}
          </div>
        </Link>
        <Link to="/orders" className="bg-white rounded-2xl border border-stone-200 p-4 hover:border-green-400">
          <div className="text-xs text-slate-500">Active Orders</div>
          <div className="text-2xl font-bold text-green-800 mt-0.5">{marketSummary.active_orders}</div>
        </Link>
      </section>

      {/* Weather Summary (Honest: shown only when live data exists) */}
      <section className="bg-white rounded-2xl border border-stone-200 p-5">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <h2 className="font-bold text-base text-slate-900 flex items-center gap-2">
            <CloudSun className="w-5 h-5 text-green-700" />
            <span>{t.nav.weather} — {district}</span>
          </h2>
          <Link to="/weather" className="text-xs font-bold text-green-700 hover:underline">
            {hi ? 'विस्तार से देखें' : 'View details'}
          </Link>
        </div>

        {loadingWeather ? (
          <p className="text-sm text-slate-500 mt-3">{t.common.loading}</p>
        ) : weather && weather.available ? (
          <div className="mt-3 space-y-2">
            <div className="flex flex-wrap gap-6 text-sm">
              <span><strong>Temp:</strong> {weather.temperature_c}°C</span>
              <span><strong>Humidity:</strong> {weather.humidity_pct}%</span>
              <span><strong>Rain:</strong> {weather.rainfall_mm} mm</span>
              <span><strong>Wind:</strong> {weather.wind_kmh} km/h</span>
            </div>
            {weather.warnings.length > 0 && (
              <div className="text-xs bg-amber-50 border border-amber-200 text-amber-900 rounded-lg px-3 py-2">
                {weather.warnings[0]}
              </div>
            )}
            <div className="text-xs text-slate-500">
              {weather.source} • {weather.last_updated}
            </div>
          </div>
        ) : (
          <p className="text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded-xl px-3.5 py-2.5 mt-3">
            {weather?.error_message ||
              (hi
                ? 'लाइव मौसम डेटा अभी उपलब्ध नहीं है।'
                : 'Live weather data is currently unavailable.')}
          </p>
        )}
      </section>

      {/* Primary Actions */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <Link
          to="/assistant"
          className="bg-green-700 text-white rounded-2xl p-5 hover:bg-green-800 transition-colors flex flex-col justify-between gap-4"
        >
          <div className="flex items-center justify-between">
            <MessageSquare className="w-6 h-6" />
            <ArrowRight className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-bold text-lg">{t.nav.assistant}</h3>
            <p className="text-xs text-green-100 mt-1">
              {hi ? 'खेती से जुड़ा कोई भी सवाल पूछें (टेक्स्ट या आवाज़)' : 'Ask farming questions via text or voice'}
            </p>
          </div>
        </Link>

        <Link
          to="/diagnosis"
          className="bg-white border border-stone-200 rounded-2xl p-5 hover:border-green-400 transition-colors flex flex-col justify-between gap-4"
        >
          <div className="flex items-center justify-between">
            <Camera className="w-6 h-6 text-green-700" />
            <ArrowRight className="w-4 h-4 text-slate-400" />
          </div>
          <div>
            <h3 className="font-bold text-lg text-slate-900">{t.nav.diagnosis}</h3>
            <p className="text-xs text-slate-600 mt-1">
              {hi ? 'फसल की फोटो व लक्षण भेजें' : 'Upload crop photo & symptoms'}
            </p>
          </div>
        </Link>

        <Link
          to="/recommendations"
          className="bg-white border border-stone-200 rounded-2xl p-5 hover:border-green-400 transition-colors flex flex-col justify-between gap-4"
        >
          <div className="flex items-center justify-between">
            <Wheat className="w-6 h-6 text-green-700" />
            <ArrowRight className="w-4 h-4 text-slate-400" />
          </div>
          <div>
            <h3 className="font-bold text-lg text-slate-900">{t.nav.recommendations}</h3>
            <p className="text-xs text-slate-600 mt-1">
              {hi ? 'सिंचाई, बुवाई और पोषण की सलाह' : 'Irrigation, sowing & nutrient plan'}
            </p>
          </div>
        </Link>
      </section>

      {/* Real Activity & Knowledge Links */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-2">
          <h3 className="font-bold text-base text-slate-900">
            {hi ? 'आपका खेत और फसल' : 'Farm & Crop Profile'}
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            {village ? `${village}, ` : ''}{district} • {primaryCrop} • {soilType} • {irrigationAvailable}
          </p>
          <Link to="/profile" className="inline-block text-xs font-bold text-green-700 hover:underline pt-1">
            {hi ? 'प्रोफाइल संपादित करें →' : 'Edit Profile →'}
          </Link>
        </div>

        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-2">
          <h3 className="font-bold text-base text-slate-900">
            {hi ? 'आपकी गतिविधि' : 'Your Recorded Activity'}
          </h3>
          <p className="text-sm text-slate-600">
            {hi
              ? `सहेजी गई बातचीत: ${recentConvCount} • सहेजी गई सिफारिशें: ${savedRecCount}`
              : `Conversations: ${recentConvCount} • Saved Recommendations: ${savedRecCount}`}
          </p>
          <Link to="/profile" className="inline-block text-xs font-bold text-green-700 hover:underline pt-1">
            {hi ? 'इतिहास देखें →' : 'View History →'}
          </Link>
        </div>

        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-2">
          <h3 className="font-bold text-base text-slate-900 flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-green-700" />
            {t.nav.knowledge}
          </h3>
          <p className="text-sm text-slate-600">
            {hi
              ? 'बिहार के लिए धान, गेहूं, मक्का, सिंचाई और भंडारण की सत्यापित जानकारी।'
              : 'Verified guides on Bihar paddy, wheat, maize, irrigation, and storage.'}
          </p>
          <Link to="/knowledge" className="inline-block text-xs font-bold text-green-700 hover:underline pt-1">
            {hi ? 'ज्ञान केंद्र खोलें →' : 'Browse Knowledge Centre →'}
          </Link>
        </div>
      </section>
    </div>
  );
}
