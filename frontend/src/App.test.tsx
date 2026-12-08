import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import axe from 'axe-core';
import { MemoryRouter } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { Layout } from './components/Layout';
import { FormattedText } from './components/FormattedText';
import Landing from './pages/Landing';
import Dashboard from './pages/Dashboard';
import Assistant from './pages/Assistant';
import Diagnosis from './pages/Diagnosis';
import Weather from './pages/Weather';
import MandiPrices from './pages/MandiPrices';
import Recommendations from './pages/Recommendations';
import Schemes from './pages/Schemes';
import Knowledge from './pages/Knowledge';
import MarketComparison from './pages/MarketComparison';
import BuyerMarketplace from './pages/BuyerMarketplace';
import OrdersTransactions from './pages/OrdersTransactions';
import AdminVerification from './pages/AdminVerification';
import Settings from './pages/Settings';
import Profile from './pages/Profile';

vi.mock('./services/db', () => ({
  loadPreferences: vi.fn().mockResolvedValue(null),
  savePreferences: vi.fn().mockResolvedValue(undefined),
  enqueueSync: vi.fn().mockResolvedValue(undefined),
  getSyncQueue: vi.fn().mockResolvedValue([]),
  removeSyncItem: vi.fn().mockResolvedValue(undefined),
  getDraft: vi.fn().mockResolvedValue(''),
  saveDraft: vi.fn().mockResolvedValue(undefined),
  cacheMarket: vi.fn().mockResolvedValue(undefined),
  getCachedMarket: vi.fn().mockResolvedValue(null),
  cacheWeather: vi.fn().mockResolvedValue(undefined),
  getCachedWeather: vi.fn().mockResolvedValue(null),
  cacheKnowledge: vi.fn().mockResolvedValue(undefined),
  getCachedKnowledge: vi.fn().mockResolvedValue(null),
  cacheSchemes: vi.fn().mockResolvedValue(undefined),
  getCachedSchemes: vi.fn().mockResolvedValue(null),
}));

async function runAxe(container: HTMLElement) {
  const results = await axe.run(container, {
    rules: {
      // jsdom does not compute visual layout/color contrast
      'color-contrast': { enabled: false },
    },
  });
  const serious = results.violations.filter(
    (v) => v.impact === 'critical' || v.impact === 'serious'
  );
  return { total: results.violations.length, serious };
}

describe('Kisan Saathi AI Frontend & Accessibility Suite', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation(async (url: string) => {
        const u = String(url);
        if (
          u.includes('/conversations') ||
          u.includes('/history') ||
          u.includes('/recommendations')
        ) {
          return { ok: true, json: async () => [] };
        }
        return {
          ok: true,
          json: async () => ({
            gemini_ai_configured: false,
            suggestions: ['मेरे धान के पत्ते पीले क्यों हो रहे हैं?'],
            available: false,
            is_sample: false,
            items: [],
            forecast: [],
            warnings: [],
            location: 'Patna, Bihar',
            source: 'Open-Meteo',
            last_updated: 'now',
            error_message: 'Unavailable in test',
          }),
        };
      })
    );
  });

  it('passes axe-core audit on Landing inside Layout and supports language switching', async () => {
    const { container } = render(
      <AppProvider>
        <MemoryRouter>
          <Layout>
            <Landing />
          </Layout>
        </MemoryRouter>
      </AppProvider>
    );
    const axeRes = await runAxe(container);
    expect(axeRes.serious).toEqual([]);

    const select = screen.getByLabelText('Language Selector');
    fireEvent.change(select, { target: { value: 'en' } });
    expect(screen.getByText(/MANDISETU — Know Your Real Net Return Before You Sell/i)).toBeInTheDocument();
    expect(document.documentElement.lang).toBe('en');
    fireEvent.change(select, { target: { value: 'te' } });
    expect(document.documentElement.lang).toBe('te');
  });

  it('passes axe-core audit on Dashboard and renders Farm Profile card', async () => {
    const { container } = render(
      <AppProvider>
        <MemoryRouter>
          <Dashboard />
        </MemoryRouter>
      </AppProvider>
    );
    expect(await screen.findByText(/आपका खेत और फसल|Farm & Crop Profile/i)).toBeInTheDocument();
    const axeRes = await runAxe(container);
    expect(axeRes.serious).toEqual([]);
  });

  it('tests Assistant API error alert, Clear button, and axe-core compliance', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 500,
        json: async () => ({ detail: 'Backend unavailable' }),
      })
    );
    const { container } = render(
      <AppProvider>
        <MemoryRouter>
          <Assistant />
        </MemoryRouter>
      </AppProvider>
    );
    const input = screen.getByPlaceholderText(/अपना खेती का सवाल लिखें/i);
    fireEvent.change(input, { target: { value: 'धान की खेती' } });
    fireEvent.click(screen.getByRole('button', { name: /भेजें/i }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable');

    // Regression: Clear button resets input & error
    fireEvent.click(screen.getByRole('button', { name: /साफ करें|Clear/i }));
    expect(input).toHaveValue('');

    const axeRes = await runAxe(container);
    expect(axeRes.serious).toEqual([]);
  });

  it('passes axe-core audit on Diagnosis, Weather, MandiPrices, Recommendations, Schemes, Knowledge, Settings, and Profile', async () => {
    for (const Page of [
      Diagnosis,
      Weather,
      MandiPrices,
      MarketComparison,
      BuyerMarketplace,
      OrdersTransactions,
      AdminVerification,
      Recommendations,
      Schemes,
      Knowledge,
      Settings,
      Profile,
    ]) {
      const { container, unmount } = render(
        <AppProvider>
          <MemoryRouter>
            <Page />
          </MemoryRouter>
        </AppProvider>
      );
      await waitFor(() => expect(container.firstChild).not.toBeNull());
      const axeRes = await runAxe(container);
      expect(axeRes.serious).toEqual([]);
      unmount();
    }
  });

  it('renders Markdown headings, lists, bold, and italic cleanly in FormattedText', () => {
    render(
      <FormattedText
        text={
          '### 1. Check Grain Moisture\n* **Step:** Dry grains.\n* **Why:** Prevents spoilage.\n\n*(Note: Prices vary daily.)*'
        }
      />
    );
    expect(screen.getByRole('heading', { level: 3 })).toHaveTextContent('1. Check Grain Moisture');
    expect(screen.getByText('Step:')).toBeInTheDocument();
    expect(screen.getByText('Why:')).toBeInTheDocument();
    expect(screen.getByText('(Note: Prices vary daily.)')).toBeInTheDocument();
  });
});
