import React, { useState, useEffect } from 'react';
import { getAdminUsers, createAdminUser, getAdminPayments, getAdminAuditLogs, processPayment, cancelPayment } from '../services/api';
import { Shield, Users, CreditCard, FileText, CheckCircle, XCircle, AlertCircle, RefreshCw, UserPlus } from 'lucide-react';

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState('payments');
  const [users, setUsers] = useState([]);
  const [payments, setPayments] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // User creation form
  const [newUser, setNewUser] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    role: 'OFFICER'
  });

  const fetchData = async () => {
    setLoading(true);
    setError('');
    try {
      if (activeTab === 'users') {
        const u = await getAdminUsers();
        setUsers(u);
      } else if (activeTab === 'payments') {
        const p = await getAdminPayments();
        setPayments(p);
      } else if (activeTab === 'audit') {
        const a = await getAdminAuditLogs();
        setAuditLogs(a);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch admin data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const handleCreateUser = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await createAdminUser(newUser);
      setSuccess(`Account created successfully for ${newUser.name} (${newUser.role})`);
      setNewUser({ name: '', email: '', phone: '', password: '', role: 'OFFICER' });
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create user.');
    }
  };

  const handleProcessPayment = async (claimId) => {
    setError('');
    setSuccess('');
    try {
      await processPayment(claimId);
      setSuccess(`Mock payment processed for Claim ${claimId}`);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to process payment.');
    }
  };

  const handleCancelPayment = async (paymentId) => {
    setError('');
    setSuccess('');
    try {
      await cancelPayment(paymentId);
      setSuccess(`Payment ${paymentId} cancelled.`);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to cancel payment.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Shield className="w-6 h-6 text-indigo-600" />
            <h1 className="text-2xl font-bold text-slate-900">Admin Security & Operations</h1>
          </div>
          <p className="text-sm text-slate-500 mt-1">System user administration, global audit logs, and payment governance</p>
        </div>
        <button
          onClick={fetchData}
          className="inline-flex items-center gap-2 px-3.5 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 text-sm font-medium rounded-lg transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh View
        </button>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg flex items-center gap-2 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className="p-4 bg-emerald-50 border border-emerald-200 text-emerald-700 rounded-lg flex items-center gap-2 text-sm">
          <CheckCircle className="w-5 h-5 flex-shrink-0" />
          <span>{success}</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex border-b border-slate-200">
        <button
          onClick={() => setActiveTab('payments')}
          className={`py-3 px-6 text-sm font-medium border-b-2 flex items-center gap-2 ${
            activeTab === 'payments' ? 'border-indigo-600 text-indigo-600' : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <CreditCard className="w-4 h-4" />
          Payment Transactions
        </button>
        <button
          onClick={() => setActiveTab('users')}
          className={`py-3 px-6 text-sm font-medium border-b-2 flex items-center gap-2 ${
            activeTab === 'users' ? 'border-indigo-600 text-indigo-600' : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <Users className="w-4 h-4" />
          User Governance
        </button>
        <button
          onClick={() => setActiveTab('audit')}
          className={`py-3 px-6 text-sm font-medium border-b-2 flex items-center gap-2 ${
            activeTab === 'audit' ? 'border-indigo-600 text-indigo-600' : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <FileText className="w-4 h-4" />
          Global Audit Trail
        </button>
      </div>

      {/* TAB: Payments */}
      {activeTab === 'payments' && (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
          <div className="p-4 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <span className="font-semibold text-slate-800 text-sm">Payment Transactions (Demo Gateway)</span>
            <span className="text-xs bg-indigo-100 text-indigo-800 font-medium px-2.5 py-0.5 rounded">MOCK ENGINE</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-600">
              <thead className="bg-slate-100 text-xs font-semibold text-slate-700 uppercase">
                <tr>
                  <th className="py-3 px-4">Transaction ID</th>
                  <th className="py-3 px-4">Claim ID</th>
                  <th className="py-3 px-4">Farmer ID</th>
                  <th className="py-3 px-4">Amount</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Reference</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {payments.length === 0 ? (
                  <tr>
                    <td colSpan="7" className="text-center py-6 text-slate-400">No payment transactions created yet.</td>
                  </tr>
                ) : (
                  payments.map((p) => (
                    <tr key={p.paymentId} className="hover:bg-slate-50">
                      <td className="py-3 px-4 font-mono text-xs font-semibold text-slate-900">{p.paymentId}</td>
                      <td className="py-3 px-4 font-mono text-xs">{p.claimId}</td>
                      <td className="py-3 px-4 font-mono text-xs">{p.farmerId}</td>
                      <td className="py-3 px-4 font-bold text-slate-900">₹{p.amount?.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-4">
                        <span className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-medium ${
                          p.status === 'PAYMENT_PROCESSED' ? 'bg-emerald-100 text-emerald-800' :
                          p.status === 'PAYMENT_FAILED' ? 'bg-red-100 text-red-800' :
                          p.status === 'CANCELLED' ? 'bg-slate-100 text-slate-600' :
                          'bg-amber-100 text-amber-800'
                        }`}>
                          {p.status}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-xs text-slate-500">{p.transactionReference || '—'}</td>
                      <td className="py-3 px-4 text-right space-x-2">
                        {p.status !== 'PAYMENT_PROCESSED' && p.status !== 'CANCELLED' && (
                          <>
                            <button
                              onClick={() => handleProcessPayment(p.claimId)}
                              className="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded text-xs font-medium"
                            >
                              Process Mock
                            </button>
                            <button
                              onClick={() => handleCancelPayment(p.paymentId)}
                              className="px-2.5 py-1 bg-red-100 hover:bg-red-200 text-red-700 rounded text-xs font-medium"
                            >
                              Cancel
                            </button>
                          </>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB: Users */}
      {activeTab === 'users' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="p-4 bg-slate-50 border-b border-slate-200">
              <h3 className="font-semibold text-slate-800 text-sm">System Registered Users</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-100 text-xs font-semibold text-slate-700 uppercase">
                  <tr>
                    <th className="py-3 px-4">User ID</th>
                    <th className="py-3 px-4">Name</th>
                    <th className="py-3 px-4">Contact</th>
                    <th className="py-3 px-4">Role</th>
                    <th className="py-3 px-4">Farmer ID</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {users.map((u) => (
                    <tr key={u.userId} className="hover:bg-slate-50">
                      <td className="py-3 px-4 font-mono text-xs font-semibold text-slate-900">{u.userId}</td>
                      <td className="py-3 px-4 font-medium text-slate-900">{u.name}</td>
                      <td className="py-3 px-4 text-xs">{u.phone || u.email || '—'}</td>
                      <td className="py-3 px-4">
                        <span className={`inline-block px-2 py-0.5 rounded text-xs font-bold ${
                          u.role === 'ADMIN' ? 'bg-purple-100 text-purple-800' :
                          u.role === 'OFFICER' ? 'bg-blue-100 text-blue-800' :
                          'bg-emerald-100 text-emerald-800'
                        }`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-xs text-slate-500">{u.farmerId || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
            <div className="flex items-center gap-2 mb-4">
              <UserPlus className="w-5 h-5 text-indigo-600" />
              <h3 className="font-semibold text-slate-900 text-base">Provision New User</h3>
            </div>
            <form onSubmit={handleCreateUser} className="space-y-4 text-sm">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Full Name</label>
                <input
                  type="text"
                  value={newUser.name}
                  onChange={(e) => setNewUser({...newUser, name: e.target.value})}
                  required
                  placeholder="e.g. Officer K. Ramana"
                  className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Role</label>
                <select
                  value={newUser.role}
                  onChange={(e) => setNewUser({...newUser, role: e.target.value})}
                  className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="OFFICER">Agricultural Officer (OFFICER)</option>
                  <option value="ADMIN">System Administrator (ADMIN)</option>
                  <option value="FARMER">Farmer Account (FARMER)</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Email / Phone</label>
                <input
                  type="text"
                  value={newUser.email}
                  onChange={(e) => setNewUser({...newUser, email: e.target.value, phone: e.target.value})}
                  required
                  placeholder="officer@ap.gov.in or phone"
                  className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Password</label>
                <input
                  type="password"
                  value={newUser.password}
                  onChange={(e) => setNewUser({...newUser, password: e.target.value})}
                  required
                  placeholder="••••••••"
                  className="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <button
                type="submit"
                className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-medium rounded-lg transition-colors"
              >
                Create Account
              </button>
            </form>
          </div>
        </div>
      )}

      {/* TAB: Audit */}
      {activeTab === 'audit' && (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
          <div className="p-4 bg-slate-50 border-b border-slate-200">
            <h3 className="font-semibold text-slate-800 text-sm">System-Wide Audit Event History</h3>
          </div>
          <div className="divide-y divide-slate-200 max-h-[500px] overflow-y-auto">
            {auditLogs.map((log) => (
              <div key={log.eventId} className="p-4 hover:bg-slate-50 flex items-start justify-between text-sm">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-bold text-slate-900">{log.claimId}</span>
                    <span className="px-2 py-0.5 bg-slate-100 text-slate-800 rounded font-semibold text-xs">{log.action}</span>
                    <span className="text-xs text-slate-500">by {log.actorId} ({log.actorRole})</span>
                  </div>
                  <p className="text-xs text-slate-500 mt-1">Status: {log.previousStatus || 'INIT'} → <strong className="text-slate-800">{log.newStatus}</strong></p>
                </div>
                <div className="text-xs text-slate-400">
                  {log.timestamp ? new Date(log.timestamp).toLocaleString() : ''}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
