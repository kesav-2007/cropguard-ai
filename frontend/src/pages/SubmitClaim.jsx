import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FilePlus, CheckCircle, AlertCircle, Copy, ArrowRight, MapPin } from 'lucide-react';
import { createClaim } from '../services/api';
import MapPicker from '../components/MapPicker';

const CROPS = ["Paddy", "Cotton", "Chilli", "Maize", "Groundnut"];
const DAMAGE_TYPES = ["Flood", "Drought", "Cyclone", "Pest", "Other"];

export default function SubmitClaim() {
  const [formData, setFormData] = useState({
    farmerId: 'FAR-2026-000001',
    surveyNumber: '',
    crop: 'Paddy',
    cultivatedAreaAcres: '',
    damageType: 'Flood',
    damageDate: new Date().toISOString().split('T')[0],
    latitude: 16.8042,
    longitude: 81.2589
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setError('');
  };

  const handleCoordsChange = ({ latitude, longitude }) => {
    setFormData((prev) => ({ ...prev, latitude, longitude }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const areaNum = parseFloat(formData.cultivatedAreaAcres);
    if (isNaN(areaNum) || areaNum <= 0) {
      setError('Cultivated area must be a number greater than 0.');
      return;
    }

    setLoading(true);
    try {
      const res = await createClaim({
        ...formData,
        cultivatedAreaAcres: areaNum
      });
      setResult(res);
    } catch (err) {
      const msg = err.response?.data?.detail || err.response?.data?.error || 'Claim submission failed. Ensure Farmer ID exists.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const copyClaimId = () => {
    if (result?.claimId) {
      navigator.clipboard.writeText(result.claimId);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-6 px-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div className="border-b border-slate-100 pb-4">
          <div className="inline-flex items-center space-x-2 text-emerald-700 font-bold text-xs uppercase tracking-wider bg-emerald-50 px-3 py-1 rounded-full mb-2">
            <FilePlus className="w-4 h-4" />
            <span>Insurance Claim Filing</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-800">Submit Crop Insurance Claim</h2>
          <p className="text-xs text-slate-500 mt-1">
            File a crop loss damage claim for satellite and agricultural officer verification.
          </p>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start space-x-2">
            <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {result ? (
          <div className="bg-emerald-50 rounded-2xl p-6 border border-emerald-200 text-center space-y-4">
            <div className="w-12 h-12 bg-emerald-600 text-white rounded-full mx-auto flex items-center justify-center shadow-lg">
              <CheckCircle className="w-6 h-6" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-emerald-900">Insurance Claim Registered!</h3>
              <p className="text-xs text-emerald-700 mt-1">Your claim has been recorded and assigned initial status: REGISTERED.</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-emerald-300 inline-block max-w-full shadow-inner my-2">
              <span className="text-xs text-slate-500 font-semibold uppercase block">Claim Reference ID</span>
              <span className="text-2xl font-extrabold font-mono text-slate-900 tracking-wider">
                {result.claimId}
              </span>
              <button
                onClick={copyClaimId}
                className="mt-2 text-xs text-agri-700 font-bold hover:underline flex items-center justify-center mx-auto space-x-1"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>{copied ? 'Copied to Clipboard!' : 'Copy Claim ID'}</span>
              </button>
            </div>

            <div className="pt-4 flex flex-col sm:flex-row gap-3 justify-center">
              <Link
                to={`/claim/status?claimId=${result.claimId}`}
                className="px-5 py-2.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white text-xs font-bold shadow flex items-center justify-center space-x-1"
              >
                <span>Track Verification Status</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <button
                onClick={() => { setResult(null); setFormData({ ...formData, surveyNumber: '', cultivatedAreaAcres: '' }); }}
                className="px-5 py-2.5 rounded-xl bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-semibold"
              >
                Submit Another Claim
              </button>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Farmer ID *</label>
              <input
                type="text"
                name="farmerId"
                required
                value={formData.farmerId}
                onChange={handleChange}
                placeholder="e.g. FAR-2026-000001"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 font-mono focus:ring-2 focus:ring-agri-500"
              />
              <p className="text-[11px] text-slate-500 mt-1">Don't have a Farmer ID? <Link to="/register" className="text-agri-700 font-semibold underline">Register here</Link>.</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Land Survey Number *</label>
                <input
                  type="text"
                  name="surveyNumber"
                  required
                  value={formData.surveyNumber}
                  onChange={handleChange}
                  placeholder="e.g. 124/3B"
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Cultivated Crop *</label>
                <select
                  name="crop"
                  value={formData.crop}
                  onChange={handleChange}
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                >
                  {CROPS.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Cultivated Area (Acres) *</label>
                <input
                  type="number"
                  step="0.1"
                  min="0.1"
                  name="cultivatedAreaAcres"
                  required
                  value={formData.cultivatedAreaAcres}
                  onChange={handleChange}
                  placeholder="e.g. 4.5"
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Damage Cause / Type *</label>
                <select
                  name="damageType"
                  value={formData.damageType}
                  onChange={handleChange}
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                >
                  {DAMAGE_TYPES.map((dt) => (
                    <option key={dt} value={dt}>{dt}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Damage Date *</label>
                <input
                  type="date"
                  name="damageDate"
                  required
                  value={formData.damageDate}
                  onChange={handleChange}
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                />
              </div>
            </div>

            {/* Field GPS Map Picker Component */}
            <MapPicker
              latitude={formData.latitude}
              longitude={formData.longitude}
              onChange={handleCoordsChange}
            />

            <div className="pt-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full py-3.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white font-bold text-sm shadow-md transition-all disabled:opacity-50"
              >
                {loading ? 'Submitting Insurance Claim...' : 'Register Claim Now'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
