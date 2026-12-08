import { useEffect, useState } from 'react';
import { ShieldAlert, ShieldCheck, Store } from 'lucide-react';
import { BIHAR_DISTRICTS } from '../constants/bihar';
import { useApp } from '../context/useApp';
import { api } from '../services/api';

export default function BuyerMarketplace() {
  const { authUser, authRole, district, t } = useApp();
  const [demands, setDemands] = useState<Array<Record<string, unknown>>>([]);
  const [verifiedOnly, setVerifiedOnly] = useState(false);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Buyer profile & demand creation (for buyer role)
  const [myBuyer, setMyBuyer] = useState<Record<string, unknown> | null>(null);
  const [businessName, setBusinessName] = useState('');
  const [buyerType, setBuyerType] = useState('Wholesaler');
  const [licenseNo, setLicenseNo] = useState('');
  const [buyerDistrict, setBuyerDistrict] = useState(district || 'Patna');

  const [demandCrop, setDemandCrop] = useState('Paddy');
  const [demandGrade, setDemandGrade] = useState('FAQ');
  const [demandQty, setDemandQty] = useState('50');
  const [demandPrice, setDemandPrice] = useState('2300');
  const [demandLoc, setDemandLoc] = useState(district || 'Patna');

  const loadData = async () => {
    try {
      const list = await api.listBuyerDemands(verifiedOnly);
      setDemands(Array.isArray(list) ? list : []);
      if (authUser && authRole === 'buyer') {
        const bp = await api.getMyBuyerProfile();
        setMyBuyer(bp);
      }
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const list = await api.listBuyerDemands(verifiedOnly);
        if (active) setDemands(Array.isArray(list) ? list : []);
        if (authUser && authRole === 'buyer') {
          const bp = await api.getMyBuyerProfile();
          if (active) setMyBuyer(bp);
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
  }, [verifiedOnly, authUser, authRole]);

  const handleSaveBuyerProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setMessage(null);
    try {
      const res = await api.upsertBuyerProfile({
        business_name: businessName,
        buyer_type: buyerType,
        license_or_gst: licenseNo,
        state: 'Bihar',
        district: buyerDistrict,
      });
      setMyBuyer(res);
      setMessage('Buyer profile submitted for admin verification.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save buyer profile.');
    }
  };

  const handleCreateDemand = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setMessage(null);
    try {
      await api.createBuyerDemand({
        commodity: demandCrop,
        grade: demandGrade,
        required_quantity_qtl: parseFloat(demandQty) || 10,
        offered_price_per_qtl: parseFloat(demandPrice) || 2000,
        delivery_location: demandLoc,
      });
      setMessage('Buyer demand published.');
      loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to publish demand.');
    }
  };

  const handleSendSellingRequest = async (d: Record<string, unknown>) => {
    setError(null);
    setMessage(null);
    if (!authUser) {
      setError('Please login as a farmer in Profile to send a selling request.');
      return;
    }
    try {
      await api.createSellingRequest({
        target_buyer_id: Number(d.buyer_id),
        commodity: String(d.commodity),
        grade: String(d.grade || 'FAQ'),
        quantity_qtl: Number(d.required_quantity_qtl) || 10,
        asking_price_per_qtl: Number(d.offered_price_per_qtl),
      });
      setMessage(`Selling request sent to ${String(d.business_name)}. View it in Orders & Payments.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not create selling request.');
    }
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl border border-stone-200 p-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Store className="w-6 h-6 text-green-700" />
            {t.nav.buyers}
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            Connect with verified agricultural buyers. Verification status is strictly enforced by platform admins.
          </p>
        </div>
        <label className="inline-flex items-center gap-2 text-xs font-bold text-slate-700 cursor-pointer">
          <input
            type="checkbox"
            checked={verifiedOnly}
            onChange={(e) => setVerifiedOnly(e.target.checked)}
            className="w-4 h-4 accent-green-700"
          />
          Verified Buyers Only
        </label>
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

      {authUser && authRole === 'buyer' && (
        <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h2 className="text-base font-bold text-slate-900">Buyer Profile & Demand Publishing</h2>
            {myBuyer && (
              <span className="px-3 py-1 rounded-full text-xs font-bold bg-stone-100 text-slate-800">
                Verification: {String(myBuyer.verification_status)}
              </span>
            )}
          </div>

          <form onSubmit={handleSaveBuyerProfile} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              type="text"
              required
              placeholder="Business Name"
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            />
            <select
              value={buyerType}
              onChange={(e) => setBuyerType(e.target.value)}
              aria-label="Buyer Type"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            >
              {['Wholesaler', 'Processor', 'Exporter', 'Retailer'].map((bt) => (
                <option key={bt} value={bt}>{bt}</option>
              ))}
            </select>
            <input
              type="text"
              required
              placeholder="GST / APMC License No"
              value={licenseNo}
              onChange={(e) => setLicenseNo(e.target.value)}
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            />
            <select
              value={buyerDistrict}
              onChange={(e) => setBuyerDistrict(e.target.value)}
              aria-label="Buyer District"
              className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
            >
              {BIHAR_DISTRICTS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
            <button
              type="submit"
              className="h-10 px-4 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 sm:col-span-4 justify-self-start cursor-pointer"
            >
              Submit / Update Buyer Verification
            </button>
          </form>

          {myBuyer?.verification_status === 'verified' && (
            <form onSubmit={handleCreateDemand} className="grid grid-cols-1 sm:grid-cols-5 gap-3 pt-3 border-t border-stone-200">
              <select
                value={demandCrop}
                onChange={(e) => setDemandCrop(e.target.value)}
                aria-label="Demand Commodity"
                className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
              >
                {['Paddy', 'Wheat', 'Maize', 'Litchi', 'Potato', 'Mustard'].map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
              <input
                type="text"
                value={demandGrade}
                onChange={(e) => setDemandGrade(e.target.value)}
                placeholder="Grade (FAQ)"
                className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
              />
              <input
                type="number"
                value={demandQty}
                onChange={(e) => setDemandQty(e.target.value)}
                placeholder="Qty (Qtl)"
                className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
              />
              <input
                type="number"
                value={demandPrice}
                onChange={(e) => setDemandPrice(e.target.value)}
                placeholder="Offer ₹/Qtl"
                className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
              />
              <input
                type="text"
                value={demandLoc}
                onChange={(e) => setDemandLoc(e.target.value)}
                placeholder="Delivery Location"
                className="h-10 px-3 rounded-xl border border-stone-300 text-sm"
              />
              <button
                type="submit"
                className="h-10 px-4 rounded-xl bg-slate-900 text-white text-xs font-bold sm:col-span-5 justify-self-start cursor-pointer"
              >
                Publish Buyer Demand
              </button>
            </form>
          )}
        </div>
      )}

      {loading ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-slate-500">
          {t.common.loading}
        </div>
      ) : demands.length === 0 ? (
        <div className="bg-white rounded-2xl border border-stone-200 p-8 text-center text-sm text-slate-600">
          No open buyer demands found. Verified buyers will appear here once approved by an administrator.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {demands.map((d) => {
            const isVerified = d.verification_status === 'verified' && !d.is_demo;
            return (
              <div key={String(d.id)} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-base text-slate-900">{String(d.business_name)}</div>
                    <div className="text-xs text-slate-500">
                      {String(d.buyer_type)} • Delivery: {String(d.delivery_location)}
                    </div>
                  </div>
                  {isVerified ? (
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-green-100 text-green-800">
                      <ShieldCheck className="w-3.5 h-3.5" />
                      Verified Buyer
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-900">
                      <ShieldAlert className="w-3.5 h-3.5" />
                      {d.is_demo ? 'Demo Buyer' : String(d.verification_status)}
                    </span>
                  )}
                </div>

                <div className="flex items-center justify-between bg-stone-50 rounded-xl p-3 text-sm">
                  <div>
                    <div className="font-bold text-slate-900">
                      {String(d.commodity)} ({String(d.grade)})
                    </div>
                    <div className="text-xs text-slate-500">
                      Required: {String(d.required_quantity_qtl)} Quintals
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-lg font-bold text-green-800">
                      ₹{String(d.offered_price_per_qtl)}/qtl
                    </div>
                  </div>
                </div>

                {authRole === 'farmer' && (
                  <button
                    type="button"
                    onClick={() => handleSendSellingRequest(d)}
                    className="w-full h-10 rounded-xl bg-green-700 text-white text-xs font-bold hover:bg-green-800 cursor-pointer"
                  >
                    Send Selling Request
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
