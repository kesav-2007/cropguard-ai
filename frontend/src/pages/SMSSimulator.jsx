import React, { useState, useEffect } from 'react';
import { MessageSquare, Send, RefreshCw, Smartphone, Search, AlertCircle } from 'lucide-react';
import { getAllSMS, getSMSHistory, sendSMS } from '../services/api';

export default function SMSSimulator() {
  const [phoneFilter, setPhoneFilter] = useState('9876543210');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const [sendPhone, setSendPhone] = useState('9876543210');
  const [sendMsg, setSendMsg] = useState('Dear Farmer, your claim CLM-2026-000001 status has been updated.');
  const [sending, setSending] = useState(false);
  const [sendResult, setSendResult] = useState('');

  const fetchSMS = async () => {
    setLoading(true);
    try {
      if (phoneFilter.trim()) {
        const data = await getSMSHistory(phoneFilter.trim());
        setMessages(data);
      } else {
        const data = await getAllSMS();
        setMessages(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSMS();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchSMS();
  };

  const handleSend = async (e) => {
    e.preventDefault();
    setSending(true);
    setSendResult('');
    try {
      await sendSMS(sendPhone, sendMsg);
      setSendResult('Simulated SMS dispatched and saved to database!');
      setPhoneFilter(sendPhone);
      fetchSMS();
    } catch (err) {
      setSendResult('Error sending simulated SMS.');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-blue-900 text-blue-50 rounded-2xl p-6 shadow-md border border-blue-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="inline-flex items-center space-x-1.5 bg-blue-800/80 px-2.5 py-0.5 rounded text-[11px] font-bold text-blue-200 uppercase tracking-wider mb-1">
            <MessageSquare className="w-3.5 h-3.5" />
            <span>Simulated Telecommunications Gateway</span>
          </div>
          <h2 className="text-2xl font-extrabold text-white">SMS Simulation Inbox</h2>
          <p className="text-xs text-blue-200 mt-1">
            View simulated text notifications dispatched to farmer mobile phones upon claim registration or status updates.
          </p>
        </div>

        <button
          onClick={fetchSMS}
          className="px-4 py-2 bg-blue-800 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition flex items-center space-x-1"
        >
          <RefreshCw className="w-4 h-4" />
          <span>Refresh Inbox</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-start">
        {/* Mobile Screen Simulator */}
        <div className="bg-slate-900 p-6 rounded-3xl shadow-2xl border-4 border-slate-700 max-w-sm mx-auto w-full text-slate-100">
          <div className="flex justify-between items-center text-[10px] text-slate-400 font-mono mb-3 px-1">
            <span>FEATURE PHONE SMS INBOX</span>
            <span className="text-blue-400 font-bold">SIMULATED</span>
          </div>

          <div className="bg-slate-800 p-4 rounded-xl border border-slate-700 min-h-[360px] max-h-[420px] overflow-y-auto space-y-3">
            {messages.length === 0 ? (
              <p className="text-xs text-slate-400 text-center py-16 italic">No messages found in SMS log.</p>
            ) : (
              messages.map((m) => (
                <div key={m.id} className="bg-blue-950/80 border border-blue-800/60 p-3 rounded-lg text-xs space-y-1">
                  <div className="flex justify-between items-center text-[10px] text-blue-300 font-mono">
                    <span>TO: {m.phone}</span>
                    <span className="bg-blue-900 text-blue-200 px-1.5 py-0.5 rounded">{m.status}</span>
                  </div>
                  <p className="text-slate-100 leading-relaxed font-sans">{m.message}</p>
                  <span className="text-[9px] text-slate-400 font-mono block text-right">
                    {new Date(m.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>

        {/* SMS Search & Test Send Box */}
        <div className="space-y-6">
          {/* Search by Phone */}
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
            <h3 className="text-sm font-bold text-slate-800">Filter Inbox by Phone Number</h3>
            <form onSubmit={handleSearch} className="flex gap-2">
              <input
                type="text"
                value={phoneFilter}
                onChange={(e) => setPhoneFilter(e.target.value)}
                placeholder="Phone number (e.g. 9876543210)"
                className="flex-1 px-3.5 py-2 text-xs rounded-xl border border-slate-300 font-mono focus:ring-2 focus:ring-blue-500"
              />
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow"
              >
                Filter
              </button>
            </form>
          </div>

          {/* Manual Test Send SMS Form */}
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
            <h3 className="text-sm font-bold text-slate-800 flex items-center">
              <Send className="w-4 h-4 text-blue-600 mr-2" />
              Dispatch Test Simulated SMS (`POST /api/sms/send`)
            </h3>

            {sendResult && (
              <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-blue-800 text-xs">
                {sendResult}
              </div>
            )}

            <form onSubmit={handleSend} className="space-y-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Target Mobile Phone *</label>
                <input
                  type="text"
                  required
                  value={sendPhone}
                  onChange={(e) => setSendPhone(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-slate-300 font-mono"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Message Content *</label>
                <textarea
                  rows={3}
                  required
                  value={sendMsg}
                  onChange={(e) => setSendMsg(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-slate-300 font-sans"
                ></textarea>
              </div>

              <button
                type="submit"
                disabled={sending}
                className="w-full py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow transition disabled:opacity-50"
              >
                {sending ? 'Dispatching...' : 'Send Simulated SMS Notification'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
