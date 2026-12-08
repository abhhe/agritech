import { lazy, Suspense } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { Layout } from './components/Layout';

const Landing = lazy(() => import('./pages/Landing'));
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Assistant = lazy(() => import('./pages/Assistant'));
const Diagnosis = lazy(() => import('./pages/Diagnosis'));
const Recommendations = lazy(() => import('./pages/Recommendations'));
const Weather = lazy(() => import('./pages/Weather'));
const MandiPrices = lazy(() => import('./pages/MandiPrices'));
const MarketComparison = lazy(() => import('./pages/MarketComparison'));
const BuyerMarketplace = lazy(() => import('./pages/BuyerMarketplace'));
const OrdersTransactions = lazy(() => import('./pages/OrdersTransactions'));
const AdminVerification = lazy(() => import('./pages/AdminVerification'));
const Schemes = lazy(() => import('./pages/Schemes'));
const Knowledge = lazy(() => import('./pages/Knowledge'));
const Profile = lazy(() => import('./pages/Profile'));
const Settings = lazy(() => import('./pages/Settings'));

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Layout>
          <Suspense
            fallback={
              <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-sm text-slate-500">
                Loading page...
              </div>
            }
          >
            <Routes>
              <Route path="/" element={<Landing />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/assistant" element={<Assistant />} />
              <Route path="/diagnosis" element={<Diagnosis />} />
              <Route path="/recommendations" element={<Recommendations />} />
              <Route path="/weather" element={<Weather />} />
              <Route path="/markets" element={<MandiPrices />} />
              <Route path="/compare" element={<MarketComparison />} />
              <Route path="/buyers" element={<BuyerMarketplace />} />
              <Route path="/orders" element={<OrdersTransactions />} />
              <Route path="/admin" element={<AdminVerification />} />
              <Route path="/schemes" element={<Schemes />} />
              <Route path="/knowledge" element={<Knowledge />} />
              <Route path="/profile" element={<Profile />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </Suspense>
        </Layout>
      </BrowserRouter>
    </AppProvider>
  );
}
