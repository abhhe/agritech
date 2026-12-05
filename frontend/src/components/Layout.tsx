import React from 'react';
import { Link, NavLink } from 'react-router-dom';
import {
  CloudSun,
  Home,
  MessageSquare,
  Settings,
  Sprout,
  User,
  Wheat,
  Wifi,
  WifiOff,
} from 'lucide-react';
import { useApp } from '../context/useApp';
import { LANGUAGE_OPTIONS, type SupportedLanguage } from '../translations';

export function Layout({ children }: { children: React.ReactNode }) {
  const { isOnline, language, setLanguage, authUser, name, t } = useApp();

  const desktopNav = [
    { to: '/', label: t.nav.landing },
    { to: '/dashboard', label: t.nav.dashboard },
    { to: '/assistant', label: t.nav.assistant },
    { to: '/diagnosis', label: t.nav.diagnosis },
    { to: '/recommendations', label: t.nav.recommendations },
    { to: '/weather', label: t.nav.weather },
    { to: '/markets', label: t.nav.markets },
    { to: '/schemes', label: t.nav.schemes },
    { to: '/knowledge', label: t.nav.knowledge },
    { to: '/profile', label: t.nav.profile },
  ];

  const mobileBottomNav = [
    { to: '/', label: language === 'en' ? 'Home' : 'होम', icon: Home },
    { to: '/assistant', label: language === 'en' ? 'AI Help' : 'AI मदद', icon: MessageSquare },
    { to: '/recommendations', label: language === 'en' ? 'Crops' : 'फसल', icon: Wheat },
    { to: '/weather', label: language === 'en' ? 'Weather' : 'मौसम', icon: CloudSun },
    { to: '/profile', label: language === 'en' ? 'Profile' : 'प्रोफाइल', icon: User },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-[#fafaf7] text-slate-900 overflow-x-hidden">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 focus:rounded-lg focus:bg-green-700 focus:text-white focus:font-bold"
      >
        Skip to main content
      </a>
      {/* Top Header */}
      <header className="sticky top-0 z-30 bg-white border-b border-stone-200 shadow-xs">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between gap-3">
          <Link to="/" className="flex items-center gap-2.5 shrink-0">
            <div className="w-9 h-9 rounded-lg bg-green-700 text-white flex items-center justify-center">
              <Sprout className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-base text-green-950 leading-tight">
                {t.brand}
              </div>
              <div className="text-[11px] text-slate-500 hidden sm:block">
                AgriTech Bihar
              </div>
            </div>
          </Link>

          {/* Right Controls */}
          <div className="flex items-center gap-2 shrink-0">
            <span
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold ${
                isOnline ? 'bg-green-100 text-green-800' : 'bg-amber-100 text-amber-900'
              }`}
            >
              {isOnline ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
              <span className="hidden sm:inline">{isOnline ? t.online : t.offline}</span>
            </span>

            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as SupportedLanguage)}
              aria-label="Language Selector"
              className="h-9 px-2 rounded-lg border border-stone-300 bg-white text-xs font-semibold text-slate-800 cursor-pointer"
            >
              {LANGUAGE_OPTIONS.map((opt) => (
                <option key={opt.code} value={opt.code}>
                  {opt.nativeLabel}
                </option>
              ))}
            </select>

            <Link
              to="/settings"
              aria-label="Settings"
              className="hidden sm:inline-flex items-center justify-center w-9 h-9 rounded-lg border border-stone-300 bg-white text-slate-700 hover:bg-stone-50"
            >
              <Settings className="w-4 h-4" />
            </Link>

            <Link
              to="/profile"
              className="hidden md:inline-flex items-center gap-1.5 px-3 h-9 rounded-lg border border-stone-300 bg-white text-xs font-semibold text-slate-700 hover:bg-stone-50"
            >
              <User className="w-3.5 h-3.5" />
              <span className="max-w-[90px] truncate">{authUser || name}</span>
            </Link>
          </div>
        </div>

        {/* Desktop Horizontal Navigation Row (no scrollbar, wraps cleanly if needed) */}
        <nav
          aria-label="Primary Navigation"
          className="hidden md:flex max-w-7xl mx-auto px-4 py-1.5 border-t border-stone-100 items-center flex-wrap gap-1"
        >
          {desktopNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `px-3 py-1.5 rounded-lg text-xs lg:text-sm font-medium whitespace-nowrap transition-colors ${
                  isActive
                    ? 'bg-green-700 text-white'
                    : 'text-slate-700 hover:bg-green-50 hover:text-green-800'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        {!isOnline && (
          <div className="bg-amber-50 border-t border-amber-200 px-4 py-2 text-xs text-amber-900 text-center font-medium">
            {t.offlineBanner}
          </div>
        )}
      </header>

      {/* Main Content */}
      <main id="main-content" className="flex-1 max-w-7xl w-full mx-auto px-4 py-6 pb-24 md:pb-8">
        {children}
      </main>

      {/* Mobile Fixed Bottom Navigation (5 horizontal items) */}
      <nav
        aria-label="Mobile Bottom Navigation"
        className="md:hidden fixed bottom-0 inset-x-0 z-40 bg-white border-t border-stone-200 shadow-lg"
      >
        <div className="grid grid-cols-5 h-16">
          {mobileBottomNav.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                className={({ isActive }) =>
                  `flex flex-col items-center justify-center gap-0.5 text-[11px] font-semibold transition-colors ${
                    isActive
                      ? 'text-green-700 bg-green-50 border-t-2 border-green-700'
                      : 'text-slate-600 hover:text-green-700'
                  }`
                }
              >
                <Icon className="w-5 h-5" />
                <span className="truncate max-w-full px-1">{item.label}</span>
              </NavLink>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
