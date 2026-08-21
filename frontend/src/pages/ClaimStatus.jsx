import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, AlertCircle, Calendar, MapPin, User, FileText, CheckCircle2 } from 'lucide-react';
import { getClaim } from '../services/api';
import StatusBadge from '../components/StatusBadge';
import ClaimTimeline from '../components/ClaimTimeline';

export default function ClaimStatus() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [claimIdInput, setClaimIdInput] = useState(searchParams.get('claimId') || 'CLM-2026-000001');
  const [claim, setClaim] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchClaimDetails = async (idToFetch) => {
    if (!idToFetch) return;
    setLoading(true);
    setError('');
    setClaim(null);

    try {
      const data = await getClaim(idToFetch.trim());
      setClaim(data);
    } catch (err) {
      setError(`Claim ID '${idToFetch}' not found. Please verify the Claim ID.`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const queryId = searchParams.get('claimId');
    if (queryId) {
      setClaimIdInput(queryId);
      fetchClaimDetails(queryId);
    } else {
      fetchClaimDetails(claimIdInput);
    }
  }, [searchParams]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (claimIdInput.trim()) {
      setSearchParams({ claimId: claimIdInput.trim() });
      fetchClaimDetails(claimIdInput.trim());
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6">
      {/* Search Input Box */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
        <h2 className="text-xl font-bold text-slate-800">Track Insurance Claim Verification</h2>
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-5 h-5 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={claimIdInput}
              onChange={(e) => setClaimIdInput(e.target.value)}
              placeholder="Enter Claim ID (e.g. CLM-2026-000001)"
              className="w-full pl-11 pr-4 py-3 text-sm rounded-xl border border-slate-300 font-mono focus:ring-2 focus:ring-agri-500"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="px-6 py-3 rounded-xl bg-agri-600 hover:bg-agri-700 text-white font-bold text-sm shadow transition-all disabled:opacity-50"
          >
            {loading ? 'Searching...' : 'Check Status'}
          </button>
        </form>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {claim && (
        <div className="space-y-6">
          {/* Claim Summary Card */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-2">
              <div>
                <span className="text-xs text-slate-400 font-mono block">CLAIM ID</span>
                <span className="text-2xl font-extrabold font-mono text-slate-900">{claim.claim_id}</span>
              </div>
              <div>
                <StatusBadge status={claim.status} />
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
              <div className="bg-slate-50 p-3 rounded-lg border border-slate-100">
                <span className="text-slate-500 block mb-1">Farmer ID</span>
                <span className="font-bold text-slate-800 font-mono">{claim.farmer_id}</span>
              </div>
              <div className="bg-slate-50 p-3 rounded-lg border border-slate-100">
                <span className="text-slate-500 block mb-1">Survey Number</span>
                <span className="font-bold text-slate-800">{claim.survey_number}</span>
              </div>
              <div className="bg-slate-50 p-3 rounded-lg border border-slate-100">
                <span className="text-slate-500 block mb-1">Crop</span>
                <span className="font-bold text-slate-800">{claim.crop}</span>
              </div>
              <div className="bg-slate-50 p-3 rounded-lg border border-slate-100">
                <span className="text-slate-500 block mb-1">Cultivated Area</span>
                <span className="font-bold text-slate-800">{claim.cultivated_area_acres} Acres</span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs pt-2">
              <div className="flex items-center space-x-2 text-slate-700">
                <AlertCircle className="w-4 h-4 text-amber-600" />
                <span>Damage Type: <strong>{claim.damage_type}</strong></span>
              </div>
              <div className="flex items-center space-x-2 text-slate-700">
                <Calendar className="w-4 h-4 text-blue-600" />
                <span>Damage Date: <strong>{claim.damage_date}</strong></span>
              </div>
            </div>

            {claim.farmer && (
              <div className="bg-emerald-50/60 p-3.5 rounded-xl border border-emerald-100 text-xs flex flex-col sm:flex-row justify-between gap-2">
                <div>
                  <span className="text-emerald-800 font-bold block">{claim.farmer.name}</span>
                  <span className="text-emerald-700">{claim.farmer.village}, {claim.farmer.mandal}, {claim.farmer.district}</span>
                </div>
                <div className="text-emerald-800 font-mono text-xs self-start">
                  Phone: {claim.farmer.phone}
                </div>
              </div>
            )}
          </div>

          {/* Interactive Claim Timeline Progress */}
          <ClaimTimeline currentStatus={claim.status} />
        </div>
      )}
    </div>
  );
}
