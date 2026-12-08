import { useEffect, useState } from 'react';
import { ShoppingBag } from 'lucide-react';
import { useApp } from '../context/useApp';
import { api } from '../services/api';

export default function OrdersTransactions() {
  const { authUser, authRole, t } = useApp();
  const [requests, setRequests] = useState<Array<Record<string, unknown>>>([]);
  const [offersByReq, setOffersByReq] = useState<Record<number, Array<Record<string, unknown>>>>({});
  const [orders, setOrders] = useState<Array<Record<string, unknown>>>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Quick request form (for farmer)
  const [commodity, setCommodity] = useState('Paddy');
  const [grade, setGrade] = useState('FAQ');
  const [qty, setQty] = useState('15');
  const [askingPrice, setAskingPrice] = useState('2250');

  const loadAll = async () => {
    if (!authUser) return;
    try {
      const [reqs, ords] = await Promise.all([
        api.listSellingRequests(authRole === 'farmer'),
        api.listOrders(),
      ]);
      setRequests(Array.isArray(reqs) ? reqs : []);
      setOrders(Array.isArray(ords) ? ords : []);
      if (authRole === 'farmer' && Array.isArray(reqs)) {
        const map: Record<number, Array<Record<string, unknown>>> = {};
        for (const r of reqs) {
          const rid = Number(r.id);
          try {
            map[rid] = await api.listOffersForRequest(rid);
          } catch {
            map[rid] = [];
          }
        }
        setOffersByReq(map);
      }
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    if (!authUser) return;
    (async () => {
      try {
        const [reqs, ords] = await Promise.all([
          api.listSellingRequests(authRole === 'farmer'),
          api.listOrders(),
        ]);
        if (!active) return;
        setRequests(Array.isArray(reqs) ? reqs : []);
        setOrders(Array.isArray(ords) ? ords : []);
        if (authRole === 'farmer' && Array.isArray(reqs)) {
          const map: Record<number, Array<Record<string, unknown>>> = {};
          for (const r of reqs) {
            const rid = Number(r.id);
            try {
              map[rid] = await api.listOffersForRequest(rid);
            } catch {
              map[rid] = [];
            }
          }
          if (active) setOffersByReq(map);
        }
      } catch {
        // ignore
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [authUser, authRole]);

  const handleCreateRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setMessage(null);
    try {
      await api.createSellingRequest({
        commodity,
        grade,
        quantity_qtl: parseFloat(qty) || 10,
        asking_price_per_qtl: parseFloat(askingPrice) || null,
      });
      setMessage('Selling request created.');
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create selling request.');
    }
  };

  const handleAcceptOffer = async (offerId: number) => {
    setError(null);
    try {
      await api.acceptOffer(offerId);
      setMessage('Offer accepted and Selling Order confirmed.');
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to accept offer.');
    }
  };

  const handleRejectOffer = async (offerId: number) => {
    setError(null);
    try {
      await api.rejectOffer(offerId);
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reject offer.');
    }
  };

  const handleDeliveryStep = async (orderId: number, status: string) => {
    setError(null);
    try {
      await api.updateOrderDelivery(orderId, { status, remarks: `Updated to ${status}` });
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not update delivery status.');
    }
  };

  const handleMarkPaid = async (orderId: number) => {
    setError(null);
    try {
      await api.updateOrderPayment(orderId, {
        payment_status: 'paid',
        payment_method: 'Bank Transfer',
        reference_no: `UTR-${orderId}-${Date.now().toString().slice(-4)}`,
      });
      loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not update payment.');
    }
  };

  if (!authUser) {
    return (
      <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-sm text-slate-600">
        Please sign in on the Profile page to manage selling requests, offers, orders, and payments.
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5">
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <ShoppingBag className="w-6 h-6 text-green-700" />
          {t.nav.orders}
        </h1>
        <p className="text-sm text-slate-600 mt-0.5">
          Track selling requests, buyer offers, order dispatch, delivery confirmation, and payment status.
        </p>
      </div>

      {message && (
        <div className="bg-green-50 border border-green-200 text-green-800 rounded-xl p-3 text-sm font-medium">
          {message}
        </div>
      )}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-xl p-3 text-sm font-medium">
          {error}
        </div>
      )}

      {authRole === 'farmer' && (
        <form onSubmit={handleCreateRequest} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
          <h2 className="text-base font-bold text-slate-900">Create New Selling Request</h2>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <select
              value={commodity}
              onChange={(e) => setCommodity(e.target.value)}
              aria-label="Commodity"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            >
              {['Paddy', 'Wheat', 'Maize', 'Litchi', 'Potato', 'Mustard'].map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <input
              type="text"
              value={grade}
              onChange={(e) => setGrade(e.target.value)}
              placeholder="Grade (FAQ)"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            />
            <input
              type="number"
              value={qty}
              onChange={(e) => setQty(e.target.value)}
              placeholder="Quantity (Qtl)"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            />
            <input
              type="number"
              value={askingPrice}
              onChange={(e) => setAskingPrice(e.target.value)}
              placeholder="Asking Price ₹/Qtl"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            />
          </div>
          <button
            type="submit"
            className="h-10 px-4 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 cursor-pointer"
          >
            Publish Selling Request
          </button>
        </form>
      )}

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
            <h2 className="text-base font-bold text-slate-900">Selling Requests & Offers ({requests.length})</h2>
            {requests.length === 0 ? (
              <p className="text-sm text-slate-500">No selling requests yet.</p>
            ) : (
              requests.map((r) => {
                const rid = Number(r.id);
                const offers = offersByReq[rid] || [];
                return (
                  <div key={rid} className="border border-stone-200 rounded-xl p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="font-bold text-sm text-slate-900">
                        #{rid} {String(r.commodity)} ({String(r.grade)}) — {String(r.quantity_qtl)} Qtl
                      </div>
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-stone-100 text-slate-700">
                        {String(r.status)}
                      </span>
                    </div>
                    {offers.map((o) => (
                      <div key={String(o.id)} className="bg-stone-50 rounded-lg p-3 text-xs flex items-center justify-between gap-2">
                        <div>
                          <div className="font-bold text-slate-900">
                            {String(o.buyer_name)} • ₹{String(o.offered_price_per_qtl)}/qtl
                          </div>
                          <div className="text-slate-500">
                            Status: {String(o.status)} • Transport: {String(o.transport_borne_by)}
                          </div>
                        </div>
                        {o.status === 'pending' && authRole === 'farmer' && (
                          <div className="flex gap-1.5">
                            <button
                              type="button"
                              onClick={() => handleAcceptOffer(Number(o.id))}
                              className="px-2.5 py-1 rounded-lg bg-green-700 text-white font-bold cursor-pointer"
                            >
                              Accept
                            </button>
                            <button
                              type="button"
                              onClick={() => handleRejectOffer(Number(o.id))}
                              className="px-2.5 py-1 rounded-lg border border-stone-300 font-semibold cursor-pointer"
                            >
                              Reject
                            </button>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                );
              })
            )}
          </div>

          <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
            <h2 className="text-base font-bold text-slate-900">Orders & Transactions ({orders.length})</h2>
            {orders.length === 0 ? (
              <p className="text-sm text-slate-500">No confirmed orders yet.</p>
            ) : (
              orders.map((o) => {
                const oid = Number(o.id);
                const status = String(o.order_status);
                const payStatus = String(o.payment_status);
                return (
                  <div key={oid} className="border border-stone-200 rounded-xl p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="font-bold text-sm text-slate-900">
                        {String(o.order_number)} • {String(o.buyer_name)}
                      </div>
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-green-100 text-green-800">
                        {status}
                      </span>
                    </div>
                    <div className="text-xs text-slate-600">
                      {String(o.quantity_qtl)} Qtl @ ₹{String(o.agreed_price_per_qtl)}/qtl • Net Payable:{' '}
                      <strong>₹{Number(o.net_payable).toLocaleString('en-IN')}</strong>
                    </div>
                    <div className="text-xs text-slate-600">
                      Payment: <strong>{payStatus}</strong>
                      {o.payment_reference ? ` (${String(o.payment_reference)})` : ''}
                    </div>
                    <div className="flex flex-wrap gap-2 pt-1">
                      {status === 'confirmed' && (
                        <button
                          type="button"
                          onClick={() => handleDeliveryStep(oid, 'dispatched')}
                          className="px-3 py-1.5 rounded-lg bg-slate-900 text-white text-xs font-bold cursor-pointer"
                        >
                          Mark Dispatched
                        </button>
                      )}
                      {status === 'dispatched' && (
                        <button
                          type="button"
                          onClick={() => handleDeliveryStep(oid, 'delivered')}
                          className="px-3 py-1.5 rounded-lg bg-green-700 text-white text-xs font-bold cursor-pointer"
                        >
                          Confirm Delivery
                        </button>
                      )}
                      {(authRole === 'buyer' || authRole === 'admin') && payStatus !== 'paid' && (
                        <button
                          type="button"
                          onClick={() => handleMarkPaid(oid)}
                          className="px-3 py-1.5 rounded-lg border border-green-700 text-green-800 text-xs font-bold cursor-pointer"
                        >
                          Record Payment
                        </button>
                      )}
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
}
