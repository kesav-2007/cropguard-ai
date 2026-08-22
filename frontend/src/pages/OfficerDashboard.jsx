import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, Search, Filter, RefreshCw, Eye, AlertCircle, FileText, CheckCircle2, Clock, Satellite, Plane, XCircle, Phone } from 'lucide-react';
import { getOfficerClaims, getOfficerStats, initiateIVRCall } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const AP_DISTRICTS = [
  "All Districts", "Eluru", "West Godavari", "East Godavari", "Krishna", "Guntur",
  "Anantapur", "Kurnool", "Chittoor", "Visakhapatnam", "Prakasam",
  "Srikakulam", "Vizianagaram", "Kadapa", "Nellore"
];

const STATUS_OPTIONS = [
  "ALL", "REGISTERED", "UNDER_REVIEW", "SATELLITE_ANALYSIS",
  "DRONE_VERIFICATION", "OFFICER_REVIEW", "APPROVED", "REJECTED"
];

const CROPS = ["All Crops", "Paddy", "Cotton", "Chilli", "Maize", "Groundnut"];

export default function OfficerDashboard() {
  const [claims, setClaims] = useState([]);
  const [stats, setStats] = useState({
    total: 0,
    REGISTERED: 0,
    UNDER_REVIEW: 0,
    SATELLITE_ANALYSIS: 0,
    DRONE_VERIFICATION: 0,
    OFFICER_REVIEW: 0,
    APPROVED: 0,
    REJECTED: 0
  });

  const [statusFilter, setStatusFilter] = useState('ALL');
  const [cropFilter, setCropFilter] = useState('All Crops');
  const [districtFilter, setDistrictFilter] = useState('All Districts');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [callingClaimId, setCallingClaimId] = useState(null);
  const [callAlert, setCallAlert] = useState('');

  const handleCallFarmer = async (claimId) => {
    setCallingClaimId(claimId);
    setCallAlert('');
    try {
      const res = await initiateIVRCall(claimId);
      setCallAlert(`✓ Voice call queued for Claim ${claimId} (${res.maskedPhone}).`);
      setTimeout(() => setCallAlert(''), 5000);
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.message || "Call failed.";
      setCallAlert(`⚠ Call failed for ${claimId}: ${detail}`);
    } finally {
      setCallingClaimId(null);
    }
  };

  const fetchData = async () => {
    setLoading(true);
    try {
      const statsData = await getOfficerStats();
      setStats(statsData);

      const params = {};
      if (statusFilter !== 'ALL') params.status = statusFilter;
      if (cropFilter !== 'All Crops') params.crop = cropFilter;
      if (districtFilter !== 'All Districts') params.district = districtFilter;
      if (searchQuery.trim()) params.search = searchQuery.trim();

      const claimsData = await getOfficerClaims(params);
      setClaims(claimsData);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [statusFilter, cropFilter, districtFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchData();
  };

  return (
    <div className="max-w-7xl mx-auto py-6 px-4 space-y-6">
      {/* Header */}
      <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-md border border-slate-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="inline-flex items-center space-x-1.5 bg-agri-800/80 px-2.5 py-0.5 rounded text-[11px] font-bold text-agri-300 uppercase tracking-wider mb-1">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>District Agricultural Officer Administration</span>
          </div>
          <h2 className="text-2xl font-extrabold">Insurance Claim Review Portal</h2>
          <p className="text-xs text-slate-400 mt-1">
            Andhra Pradesh Crop Loss Verification Dashboard & Officer Approvals
          </p>
        </div>

        <button
          onClick={fetchData}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-xl text-xs font-bold transition flex items-center space-x-1 border border-slate-700"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh Claims</span>
        </button>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
          <span className="text-xs text-slate-500 font-semibold uppercase block">Total</span>
          <span className="text-2xl font-extrabold text-slate-900">{stats.total}</span>
        </div>

        <div className="bg-blue-50 p-4 rounded-xl border border-blue-200 shadow-sm text-center">
          <span className="text-[11px] text-blue-700 font-semibold uppercase block">Registered</span>
          <span className="text-2xl font-extrabold text-blue-900">{stats.REGISTERED || 0}</span>
        </div>

        <div className="bg-amber-50 p-4 rounded-xl border border-amber-200 shadow-sm text-center">
          <span className="text-[11px] text-amber-700 font-semibold uppercase block">Under Review</span>
          <span className="text-2xl font-extrabold text-amber-900">{stats.UNDER_REVIEW || 0}</span>
        </div>

        <div className="bg-purple-50 p-4 rounded-xl border border-purple-200 shadow-sm text-center">
          <span className="text-[11px] text-purple-700 font-semibold uppercase block">Satellite</span>
          <span className="text-2xl font-extrabold text-purple-900">{stats.SATELLITE_ANALYSIS || 0}</span>
        </div>

        <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-200 shadow-sm text-center">
          <span className="text-[11px] text-indigo-700 font-semibold uppercase block">Drone</span>
          <span className="text-2xl font-extrabold text-indigo-900">{stats.DRONE_VERIFICATION || 0}</span>
        </div>

        <div className="bg-emerald-50 p-4 rounded-xl border border-emerald-200 shadow-sm text-center">
          <span className="text-[11px] text-emerald-700 font-semibold uppercase block">Approved</span>
          <span className="text-2xl font-extrabold text-emerald-900">{stats.APPROVED || 0}</span>
        </div>

        <div className="bg-rose-50 p-4 rounded-xl border border-rose-200 shadow-sm text-center">
          <span className="text-[11px] text-rose-700 font-semibold uppercase block">Rejected</span>
          <span className="text-2xl font-extrabold text-rose-900">{stats.REJECTED || 0}</span>
        </div>
      </div>

      {/* Filter and Search Toolbar */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4">
        <form onSubmit={handleSearchSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">Search Keyword</label>
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Claim ID, Farmer, Phone, Survey..."
                className="w-full pl-9 pr-3 py-2 text-xs rounded-xl border border-slate-300 focus:ring-2 focus:ring-slate-500"
              />
            </div>
          </div>

          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">Filter Status</label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 focus:ring-2 focus:ring-slate-500"
            >
              {STATUS_OPTIONS.map((st) => (
                <option key={st} value={st}>{st}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">Filter Crop</label>
            <select
              value={cropFilter}
              onChange={(e) => setCropFilter(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 focus:ring-2 focus:ring-slate-500"
            >
              {CROPS.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-[11px] font-bold text-slate-600 block mb-1">Filter District</label>
            <select
              value={districtFilter}
              onChange={(e) => setDistrictFilter(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-xl border border-slate-300 focus:ring-2 focus:ring-slate-500"
            >
              {AP_DISTRICTS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>
        </form>
      </div>

      {/* Claims Data Table */}
      <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
        <div className="flex justify-between items-center pb-2 border-b border-slate-100">
          <h3 className="text-sm font-bold text-slate-800">Submitted Insurance Claims Records</h3>
          <span className="text-xs text-slate-500">{claims.length} Records found</span>
        </div>

        {callAlert && (
          <div className={`p-3 rounded-xl text-xs font-bold ${callAlert.includes('✓') ? 'bg-emerald-50 border border-emerald-200 text-emerald-900' : 'bg-rose-50 border border-rose-200 text-rose-800'}`}>
            {callAlert}
          </div>
        )}

        {claims.length === 0 ? (
          <p className="text-xs text-slate-500 text-center py-12">No claims matching the selected filters.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold bg-slate-50">
                  <th className="py-3 px-3">Claim ID</th>
                  <th className="py-3 px-3">Farmer</th>
                  <th className="py-3 px-3">District</th>
                  <th className="py-3 px-3">Crop</th>
                  <th className="py-3 px-3">Area</th>
                  <th className="py-3 px-3">Damage</th>
                  <th className="py-3 px-3">Status</th>
                  <th className="py-3 px-3">Created Date</th>
                  <th className="py-3 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {claims.map((c) => (
                  <tr key={c.claim_id} className="hover:bg-slate-50">
                    <td className="py-3 px-3 font-mono font-bold text-slate-900">{c.claim_id}</td>
                    <td className="py-3 px-3 font-medium">
                      {c.farmer ? c.farmer.name : c.farmer_id}
                    </td>
                    <td className="py-3 px-3">{c.farmer ? c.farmer.district : '-'}</td>
                    <td className="py-3 px-3 font-semibold text-slate-700">{c.crop}</td>
                    <td className="py-3 px-3">{c.cultivated_area_acres} Acres</td>
                    <td className="py-3 px-3">{c.damage_type}</td>
                    <td className="py-3 px-3"><StatusBadge status={c.status} /></td>
                    <td className="py-3 px-3 text-slate-500">{new Date(c.created_at).toLocaleDateString()}</td>
                    <td className="py-3 px-3 text-right space-x-2">
                      <button
                        type="button"
                        onClick={() => handleCallFarmer(c.claim_id)}
                        disabled={callingClaimId === c.claim_id}
                        className="inline-flex items-center px-2.5 py-1.5 rounded-lg bg-emerald-700 hover:bg-emerald-800 disabled:opacity-50 text-white font-bold text-[11px] shadow-sm transition"
                      >
                        <Phone className="w-3 h-3 mr-1" />
                        <span>{callingClaimId === c.claim_id ? 'Calling...' : 'Call'}</span>
                      </button>

                      <Link
                        to={`/officer/claims/${c.claim_id}`}
                        className="inline-flex items-center px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-900 text-white font-bold text-[11px] shadow-sm transition"
                      >
                        <Eye className="w-3.5 h-3.5 mr-1" />
                        <span>Inspect</span>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
