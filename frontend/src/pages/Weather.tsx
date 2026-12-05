import { useEffect, useState } from 'react';
import { AlertTriangle, CloudRain, CloudSun, Droplets, RefreshCw, Thermometer, Wind } from 'lucide-react';
import { BIHAR_DISTRICTS } from '../constants/bihar';
import { useApp } from '../context/useApp';
import { api, type WeatherResponse } from '../services/api';
import { cacheWeather, getCachedWeather } from '../services/db';

export default function Weather() {
  const { district, setDistrict, language, isOnline, t } = useApp();
  const hi = language !== 'en';
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchAndSetWeather = async (targetDistrict: string) => {
    setLoading(true);
    if (isOnline) {
      try {
        const res = await api.getWeather(targetDistrict);
        setWeather(res);
        if (res.available) await cacheWeather(targetDistrict, res);
        setLoading(false);
        return;
      } catch {
        // fallback to cache
      }
    }
    const cached = await getCachedWeather<WeatherResponse>(targetDistrict);
    setWeather(
      cached || {
        available: false,
        location: `${targetDistrict}, Bihar`,
        temperature_c: null,
        humidity_pct: null,
        rainfall_mm: null,
        wind_kmh: null,
        condition: null,
        forecast: [],
        warnings: [],
        source: 'Offline / Unavailable',
        last_updated: 'N/A',
        error_message: hi
          ? 'लाइव मौसम डेटा उपलब्ध नहीं है। इंटरनेट कनेक्शन जांचें।'
          : 'Live weather is unavailable offline. Connect to the internet and retry.',
      }
    );
    setLoading(false);
  };

  useEffect(() => {
    let active = true;
    (async () => {
      if (isOnline) {
        try {
          const res = await api.getWeather(district);
          if (active) setWeather(res);
          if (res.available) await cacheWeather(district, res);
          if (active) setLoading(false);
          return;
        } catch {
          // fallback
        }
      }
      const cached = await getCachedWeather<WeatherResponse>(district);
      if (active) {
        setWeather(
          cached || {
            available: false,
            location: `${district}, Bihar`,
            temperature_c: null,
            humidity_pct: null,
            rainfall_mm: null,
            wind_kmh: null,
            condition: null,
            forecast: [],
            warnings: [],
            source: 'Offline / Unavailable',
            last_updated: 'N/A',
            error_message: hi
              ? 'लाइव मौसम डेटा उपलब्ध नहीं है। इंटरनेट कनेक्शन जांचें।'
              : 'Live weather is unavailable offline. Connect to the internet and retry.',
          }
        );
        setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [district, isOnline, hi]);

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <CloudSun className="w-6 h-6 text-green-700" />
            {t.nav.weather}
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            {hi
              ? 'अपने जिले का वर्तमान मौसम, बारिश और 3 दिन का पूर्वानुमान देखें।'
              : 'Live district weather, rainfall, and 3-day forecast via Open-Meteo.'}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            aria-label="Select District"
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white text-sm font-semibold"
          >
            {BIHAR_DISTRICTS.map((d) => (
              <option key={d} value={d}>{d}, Bihar</option>
            ))}
          </select>

          <button
            type="button"
            onClick={() => fetchAndSetWeather(district)}
            className="h-11 px-4 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 cursor-pointer"
          >
            {hi ? 'मौसम देखें' : 'Get Weather'}
          </button>

          <button
            type="button"
            onClick={() => fetchAndSetWeather(district)}
            className="h-11 px-3 rounded-xl border border-stone-300 bg-white hover:bg-stone-50 cursor-pointer"
            aria-label="Refresh weather"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : weather && weather.available ? (
        <div className="space-y-4">
          {weather.warnings.length > 0 && (
            <div className="bg-red-50 border border-red-200 text-red-900 rounded-2xl p-4 space-y-1">
              {weather.warnings.map((w) => (
                <div key={w} className="flex items-center gap-2 text-sm font-semibold">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{w}</span>
                </div>
              ))}
            </div>
          )}

          <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h2 className="text-lg font-bold text-slate-900">{weather.location}</h2>
              <span className="text-xs text-slate-500">
                {weather.source} • {weather.last_updated}
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="bg-stone-50 rounded-xl p-4">
                <div className="text-xs text-slate-600 flex items-center gap-1">
                  <Thermometer className="w-4 h-4 text-green-700" />
                  {hi ? 'तापमान' : 'Temperature'}
                </div>
                <div className="text-2xl font-bold text-slate-900 mt-1">{weather.temperature_c}°C</div>
              </div>
              <div className="bg-stone-50 rounded-xl p-4">
                <div className="text-xs text-slate-600 flex items-center gap-1">
                  <Droplets className="w-4 h-4 text-green-700" />
                  {hi ? 'नमी' : 'Humidity'}
                </div>
                <div className="text-2xl font-bold text-slate-900 mt-1">{weather.humidity_pct}%</div>
              </div>
              <div className="bg-stone-50 rounded-xl p-4">
                <div className="text-xs text-slate-600 flex items-center gap-1">
                  <CloudRain className="w-4 h-4 text-green-700" />
                  {hi ? 'बारिश' : 'Rainfall'}
                </div>
                <div className="text-2xl font-bold text-slate-900 mt-1">{weather.rainfall_mm} mm</div>
              </div>
              <div className="bg-stone-50 rounded-xl p-4">
                <div className="text-xs text-slate-600 flex items-center gap-1">
                  <Wind className="w-4 h-4 text-green-700" />
                  {hi ? 'हवा' : 'Wind'}
                </div>
                <div className="text-2xl font-bold text-slate-900 mt-1">{weather.wind_kmh} km/h</div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-stone-200 p-5">
            <h3 className="text-base font-bold text-slate-900 mb-3">
              {hi ? '3 दिन का पूर्वानुमान' : '3-Day Forecast'}
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {weather.forecast.map((d) => (
                <div key={d.date} className="rounded-xl border border-stone-200 bg-stone-50 p-4">
                  <div className="font-bold text-slate-900">{d.day_label}</div>
                  <div className="text-xs text-slate-500">{d.date}</div>
                  <div className="mt-2 text-sm font-semibold">{d.temp_min_c}°C – {d.temp_max_c}°C</div>
                  <div className="text-xs text-slate-600 mt-1">Rain: {d.rain_mm} mm • {d.condition}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-6 space-y-3">
          <div className="font-bold text-amber-950">
            {hi ? 'लाइव मौसम डेटा उपलब्ध नहीं है' : 'Live Weather Unavailable'}
          </div>
          <p className="text-sm text-amber-900">{weather?.error_message}</p>
          <div className="text-xs text-amber-800">
            Location: {weather?.location} • Source: {weather?.source}
          </div>
          <button
            type="button"
            onClick={() => fetchAndSetWeather(district)}
            className="px-4 h-10 rounded-xl bg-amber-900 text-white text-xs font-bold cursor-pointer"
          >
            {t.common.retry}
          </button>
        </div>
      )}
    </div>
  );
}
