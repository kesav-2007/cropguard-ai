import React, { useState } from 'react';
import { UserCheck, Phone, MapPin, CheckCircle, AlertCircle, Copy, ArrowRight } from 'lucide-react';
import { registerFarmer } from '../services/api';
import { Link } from 'react-router-dom';

const AP_DISTRICTS = [
  "Eluru", "West Godavari", "East Godavari", "Krishna", "Guntur",
  "Anantapur", "Kurnool", "Chittoor", "Visakamapatnam", "Prakasam",
  "Srikakulam", "Vizianagaram", "Kadapa", "Nellore"
];

export default function FarmerRegister() {
  const [formData, setFormData] = useState({
    name: '',
    phone: '',
    district: 'Eluru',
    mandal: '',
    village: ''
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const res = await registerFarmer(formData);
      setResult(res);
    } catch (err) {
      const msg = err.response?.data?.detail || err.response?.data?.error || 'Registration failed. Please check inputs.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const copyFarmerId = () => {
    if (result?.farmerId) {
      navigator.clipboard.writeText(result.farmerId);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="max-w-2xl mx-auto py-6 px-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div className="border-b border-slate-100 pb-4">
          <div className="inline-flex items-center space-x-2 text-agri-700 font-bold text-xs uppercase tracking-wider bg-agri-50 px-3 py-1 rounded-full mb-2">
            <UserCheck className="w-4 h-4" />
            <span>New Registration</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-800">Farmer Registration</h2>
          <p className="text-xs text-slate-500 mt-1">
            Register your profile to enable crop insurance claim registration via Web or Keypad phone.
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
              <h3 className="text-xl font-bold text-emerald-900">Registration Successful!</h3>
              <p className="text-xs text-emerald-700 mt-1">Your unique Farmer ID has been created in the database.</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-emerald-300 inline-block max-w-full shadow-inner my-2">
              <span className="text-xs text-slate-500 font-semibold uppercase block">Farmer ID</span>
              <span className="text-2xl font-extrabold font-mono text-slate-900 tracking-wider">
                {result.farmerId}
              </span>
              <button
                onClick={copyFarmerId}
                className="mt-2 text-xs text-agri-700 font-bold hover:underline flex items-center justify-center mx-auto space-x-1"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>{copied ? 'Copied to Clipboard!' : 'Copy Farmer ID'}</span>
              </button>
            </div>

            <div className="pt-4 flex flex-col sm:flex-row gap-3 justify-center">
              <Link
                to="/claim/new"
                className="px-5 py-2.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white text-xs font-bold shadow flex items-center justify-center space-x-1"
              >
                <span>Submit Insurance Claim</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <button
                onClick={() => { setResult(null); setFormData({ name: '', phone: '', district: 'Eluru', mandal: '', village: '' }); }}
                className="px-5 py-2.5 rounded-xl bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-semibold"
              >
                Register Another Farmer
              </button>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Full Name *</label>
              <input
                type="text"
                name="name"
                required
                value={formData.name}
                onChange={handleChange}
                placeholder="e.g. Ravi Kumar"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500 focus:border-agri-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Mobile Phone Number (10-Digit) *</label>
              <div className="relative">
                <span className="absolute left-3 top-3 text-slate-400 text-xs font-mono">+91</span>
                <input
                  type="tel"
                  name="phone"
                  required
                  pattern="[6-9][0-9]{9}"
                  maxLength={10}
                  value={formData.phone}
                  onChange={handleChange}
                  placeholder="9876543210"
                  className="w-full pl-12 pr-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500 focus:border-agri-500 font-mono"
                />
              </div>
              <p className="text-[11px] text-slate-500 mt-1">This phone number will also be used for keypad IVR identification & SMS alerts.</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">District *</label>
                <select
                  name="district"
                  value={formData.district}
                  onChange={handleChange}
                  className="w-full px-3 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                >
                  {AP_DISTRICTS.map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Mandal *</label>
                <input
                  type="text"
                  name="mandal"
                  required
                  value={formData.mandal}
                  onChange={handleChange}
                  placeholder="e.g. Bhimadole"
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Village *</label>
                <input
                  type="text"
                  name="village"
                  required
                  value={formData.village}
                  onChange={handleChange}
                  placeholder="e.g. Pulla"
                  className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-300 focus:ring-2 focus:ring-agri-500"
                />
              </div>
            </div>

            <div className="pt-4">
              <button
                type="submit"
                disabled={loading}
                className="w-full py-3.5 rounded-xl bg-agri-600 hover:bg-agri-700 text-white font-bold text-sm shadow-md transition-all disabled:opacity-50"
              >
                {loading ? 'Registering Farmer...' : 'Complete Farmer Registration'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
