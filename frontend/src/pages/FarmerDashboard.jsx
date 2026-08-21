import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { User, Sprout, Search, FileText, Plus, AlertCircle, Download, CheckCircle2, Clock, ShieldCheck, CreditCard } from 'lucide-react';
import { getFarmer, getFarmerClaims, getFarmerClaimStatus, getClaimReportPdfUrl, getPaymentReceiptPdfUrl } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const STAGES = [
  { key: "REGISTERED", label: "Registered" },
  { key: "UNDER_REVIEW", label: "Under Review" },
  { key: "SATELLITE_ANALYSIS", label: "Satellite Analysis" },
  { key: "AI_ASSESSMENT", label: "AI Assessment" },
  { key: "OFFICER_REVIEW", label: "Officer Review" },
  { key: "DRONE_VERIFICATION_REQUESTED", label: "Drone Verification" },
  { key: "FIELD_VERIFICATION", label: "Officer Verification" },
  { key: "PAYOUT_CALCULATED", label: "Payout Calculated" },
  { key: "APPROVED", label: "Approved" }
];

const getStageIndex = (status) => {
  if (status === "APPROVED" || status === "OFFICER_APPROVED" || status.includes("PAYMENT")) return 8;
  if (status === "REJECTED") return -1;
  if (status === "PAYOUT_CALCULATED" || status === "PENDING_OFFICER_APPROVAL") return 7;
  if (status === "FIELD_VERIFICATION") return 6;
  if (status.includes("DRONE")) return 5;
  if (status === "OFFICER_REVIEW") return 4;
  if (status === "AI_ASSESSMENT") return 3;
  if (status === "SATELLITE_ANALYSIS") return 2;
  if (status === "UNDER_REVIEW") return 1;
  return 0;
};

export default function FarmerDashboard() {
  const [farmerIdInput, setFarmerIdInput] = useState('FAR-2026-000001');
  const [farmer, setFarmer] = useState(null);
  const [claims, setClaims] = useState([]);
  const [claimStatuses, setClaimStatuses] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadFarmerData = async (idToFetch) => {
    if (!idToFetch) return;
    setLoading(true);
    setError('');

    try {
      const farmerData = await getFarmer(idToFetch.trim());
      setFarmer(farmerData);
      const claimsData = await getFarmerClaims(idToFetch.trim());
      setClaims(claimsData);

      const statusMap = {};
      for (const c of claimsData) {
        try {
          const st = await getFarmerClaimStatus(c.claim_id);
          statusMap[c.claim_id] = st;
        } catch (e) {}
      }
      setClaimStatuses(statusMap);

    } catch (err) {
      setError(`Farmer ID '${idToFetch}' not found.`);
      setFarmer(null);
      setClaims([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFarmerData(farmerIdInput);
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    loadFarmerData(farmerIdInput);
  };

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
        <h2 className="text-xl font-extrabold text-slate-800">Farmer Claims Portal</h2>
        <form onSubmit={handleSearch} className="flex gap-3">
          <input
            type="text"
            value={farmerIdInput}
            onChange={(e) => setFarmerIdInput(e.target.value)}
            placeholder="Enter Farmer ID (e.g. FAR-2026-000001)"
            className="flex-1 px-4 py-2.5 text-sm rounded-xl border border-slate-300 font-mono focus:ring-2 focus:ring-agri-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white font-bold text-sm shadow transition-all disabled:opacity-50"
          >
            Load Profile
          </button>
        </form>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {farmer && (
        <div className="space-y-6">
          {/* Farmer Profile Header */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div>
              <span className="text-xs text-agri-700 font-bold uppercase tracking-wider block font-mono">{farmer.farmer_id}</span>
              <h3 className="text-2xl font-extrabold text-slate-800">{farmer.name}</h3>
              <p className="text-xs text-slate-500 mt-1">
                {farmer.village}, {farmer.mandal} Mandal, {farmer.district} District
              </p>
            </div>
            <div className="flex items-center space-x-3">
              <Link
                to="/claim/new"
                className="px-4 py-2.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white font-extrabold text-xs shadow flex items-center space-x-1"
              >
                <Plus className="w-4 h-4" />
                <span>Submit New Claim</span>
              </Link>
            </div>
          </div>

          {/* Claim Cards List */}
          <div className="space-y-6">
            <h4 className="text-base font-extrabold text-slate-800 flex items-center justify-between">
              <span>Your Crop Claims Lifecycle History</span>
              <span className="text-xs bg-slate-100 px-3 py-1 rounded-full font-bold text-slate-600">{claims.length} Claims</span>
            </h4>

            {claims.length === 0 ? (
              <div className="bg-white p-8 rounded-2xl border border-slate-200 text-center text-slate-500 text-xs">
                No insurance claims registered yet for this farmer profile.
              </div>
            ) : (
              claims.map((c) => {
                const stInfo = claimStatuses[c.claim_id] || {};
                const currentStageIdx = getStageIndex(c.status);
                const isRejected = c.status === "REJECTED";
                const payStatus = stInfo.paymentStatus;

                return (
                  <div key={c.claim_id} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-5">
                    {/* Header */}
                    <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-4 border-b border-slate-100 gap-3">
                      <div>
                        <div className="flex items-center space-x-2">
                          <span className="font-mono font-extrabold text-slate-900 text-base">{c.claim_id}</span>
                          <StatusBadge status={c.status} />
                        </div>
                        <p className="text-xs text-slate-500 mt-0.5 font-medium">
                          Crop: <strong className="text-slate-700">{c.crop}</strong> | Survey: <strong className="font-mono text-slate-700">{c.survey_number}</strong> | Area: <strong className="text-slate-700">{c.cultivated_area_acres} Acres</strong>
                        </p>
                      </div>

                      {/* Download PDF Button */}
                      <div className="flex items-center space-x-2">
                        {payStatus === "PAYMENT_PROCESSED" && (
                          <a
                            href={getPaymentReceiptPdfUrl(c.claim_id)}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="px-3.5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-extrabold text-xs shadow flex items-center space-x-1.5 transition"
                          >
                            <CreditCard className="w-4 h-4 text-emerald-200" />
                            <span>Payment Receipt PDF</span>
                          </a>
                        )}
                        <a
                          href={getClaimReportPdfUrl(c.claim_id)}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-extrabold text-xs shadow flex items-center space-x-1.5 transition"
                        >
                          <Download className="w-4 h-4 text-emerald-400" />
                          <span>Claim Report PDF</span>
                        </a>
                      </div>
                    </div>

                    {/* Verified Details & Payout Summary */}
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs font-mono">
                      <div>
                        <span className="text-slate-400 block text-[10px]">Verified Crop Damage:</span>
                        <span className="font-extrabold text-amber-700 text-sm">
                          {stInfo.verifiedDamagePercent ? `${stInfo.verifiedDamagePercent}%` : 'Pending Officer Review'}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-400 block text-[10px]">Approved Claim Payout:</span>
                        <span className="font-extrabold text-emerald-700 text-sm">
                          {stInfo.estimatedPayout ? `₹${stInfo.estimatedPayout.toLocaleString('en-IN')}` : 'Calculating...'}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-400 block text-[10px]">Simulated Payment Status:</span>
                        <span className={`font-extrabold text-xs ${payStatus === 'PAYMENT_PROCESSED' ? 'text-emerald-700' : payStatus === 'PAYMENT_FAILED' ? 'text-rose-700' : 'text-slate-700'}`}>
                          {payStatus ? payStatus.replace('_', ' ') : 'Pending Processing'}
                        </span>
                      </div>
                    </div>

                    {/* Phase 6 Payment Status Card */}
                    {payStatus && (
                      <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 space-y-2 text-xs">
                        <div className="flex justify-between items-center">
                          <span className="font-extrabold text-emerald-900 flex items-center space-x-1.5">
                            <ShieldCheck className="w-4 h-4 text-emerald-600" />
                            <span>Direct Benefit Transfer Payment Status:</span>
                          </span>
                          <span className="text-[10px] font-mono text-emerald-700 uppercase font-extrabold">
                            {payStatus === 'PAYMENT_PROCESSED' ? '✓ PAYMENT PROCESSED' : payStatus}
                          </span>
                        </div>

                        {stInfo.transactionReference && (
                          <p className="font-mono text-slate-700 text-[11px]">
                            Transaction ID: <strong className="text-slate-900">{stInfo.transactionReference}</strong> | Processed: {stInfo.paymentProcessedAt ? new Date(stInfo.paymentProcessedAt).toLocaleDateString() : 'Today'}
                          </p>
                        )}

                        <span className="text-[10px] text-emerald-800 font-bold block">
                          SIMULATED PAYMENT — DEMONSTRATION ONLY
                        </span>
                      </div>
                    )}

                    {/* Visual Timeline Bar */}
                    <div className="space-y-2 pt-2">
                      <span className="text-xs font-bold text-slate-700 block">Claim Processing Timeline:</span>
                      
                      {isRejected ? (
                        <div className="p-3 bg-rose-50 border border-rose-200 text-rose-900 text-xs font-bold rounded-xl flex items-center space-x-2">
                          <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" />
                          <span>Claim Rejected by Agricultural Officer. Please contact officer for details.</span>
                        </div>
                      ) : (
                        <div className="overflow-x-auto pb-2">
                          <div className="flex items-center min-w-[650px] justify-between relative text-[11px] font-medium">
                            {STAGES.map((stg, idx) => {
                              const isPassed = idx <= currentStageIdx;
                              const isCurrent = idx === currentStageIdx;

                              return (
                                <div key={stg.key} className="flex-1 flex flex-col items-center relative z-10">
                                  <div className={`w-7 h-7 rounded-full flex items-center justify-center font-bold text-xs shadow-sm transition ${
                                    isPassed ? 'bg-emerald-600 text-white' : 'bg-slate-200 text-slate-500'
                                  }`}>
                                    {isPassed ? <CheckCircle2 className="w-4 h-4 text-white" /> : (idx + 1)}
                                  </div>
                                  <span className={`text-[10px] mt-1 text-center font-bold max-w-[70px] ${
                                    isCurrent ? 'text-emerald-700 font-extrabold' : isPassed ? 'text-slate-700' : 'text-slate-400'
                                  }`}>
                                    {stg.label}
                                  </span>
                                </div>
                              );
                            })}
                          </div>
                        </div>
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
