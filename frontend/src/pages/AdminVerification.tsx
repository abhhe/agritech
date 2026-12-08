import { useEffect, useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import { useApp } from '../context/useApp';
import { api } from '../services/api';

export default function AdminVerification() {
  const { authRole, t } = useApp();
  const [buyers, setBuyers] = useState<Array<Record<string, unknown>>>([]);
  const [monitoring, setMonitoring] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const [list, mon] = await Promise.all([
        api.listBuyerVerifications('all'),
        api.getAdminMonitoring(),
      ]);
      setBuyers(Array.isArray(list) ? list : []);
      setMonitoring(mon);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Admin access required.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    if (authRole === 'admin') {
      Promise.all([
        api.listBuyerVerifications('all'),
        api.getAdminMonitoring(),
      ])
        .then(([list, mon]) => {
          if (!active) return;
          setBuyers(Array.isArray(list) ? list : []);
          setMonitoring(mon);
        })
        .catch((err) => {
          if (active) setError(err instanceof Error ? err.message : 'Admin access required.');
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }
    return () => {
      active = false;
    };
  }, [authRole]);

  const handleVerify = async (buyerId: number, status: 'verified' | 'rejected') => {
    try {
      await api.verifyBuyer(buyerId, { status, notes: `Reviewed by admin (${status})` });
      loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Verification update failed.');
    }
  };

  if (authRole !== 'admin') {
    return (
      <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-sm text-slate-600">
        Platform Administrator role required to access verification and monitoring controls.
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <ShieldCheck className="w-6 h-6 text-green-700" />
          Admin Verification & Market Monitoring
        </h1>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-xl p-3 text-sm">{error}</div>
      )}

      {monitoring && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div className="bg-white rounded-xl border border-stone-200 p-4">
            <div className="text-xs text-slate-500">Live Market Cache</div>
            <div className="text-xl font-bold text-slate-900">{String(monitoring.cached_live_market_records)}</div>
          </div>
          <div className="bg-white rounded-xl border border-stone-200 p-4">
            <div className="text-xs text-slate-500">Pending Buyers</div>
            <div className="text-xl font-bold text-amber-700">{String(monitoring.pending_buyers)}</div>
          </div>
          <div className="bg-white rounded-xl border border-stone-200 p-4">
            <div className="text-xs text-slate-500">Verified Buyers</div>
            <div className="text-xl font-bold text-green-700">{String(monitoring.verified_buyers)}</div>
          </div>
          <div className="bg-white rounded-xl border border-stone-200 p-4">
            <div className="text-xs text-slate-500">Total Orders</div>
            <div className="text-xl font-bold text-slate-900">{String(monitoring.total_orders)}</div>
          </div>
        </div>
      )}

      <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
        <h2 className="text-base font-bold text-slate-900">Buyer Verification Queue</h2>
        {loading ? (
          <p className="text-sm text-slate-500">{t.common.loading}</p>
        ) : buyers.length === 0 ? (
          <p className="text-sm text-slate-500">No buyer profiles registered.</p>
        ) : (
          buyers.map((b) => (
            <div key={String(b.id)} className="border border-stone-200 rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="font-bold text-sm text-slate-900">
                  {String(b.business_name)} ({String(b.buyer_type)})
                </div>
                <div className="text-xs text-slate-500">
                  License/GST: {String(b.license_or_gst)} • {String(b.district)}, {String(b.state)} • Status:{' '}
                  <strong>{String(b.verification_status)}</strong>
                </div>
              </div>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => handleVerify(Number(b.id), 'verified')}
                  className="px-3 py-1.5 rounded-lg bg-green-700 text-white text-xs font-bold cursor-pointer"
                >
                  Approve
                </button>
                <button
                  type="button"
                  onClick={() => handleVerify(Number(b.id), 'rejected')}
                  className="px-3 py-1.5 rounded-lg border border-red-300 text-red-700 text-xs font-bold cursor-pointer"
                >
                  Reject
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
