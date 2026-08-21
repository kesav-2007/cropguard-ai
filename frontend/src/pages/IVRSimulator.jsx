import React, { useState, useEffect } from 'react';
import { Phone, PhoneOff, Volume2, RotateCcw, MessageSquare, Globe, Sparkles } from 'lucide-react';
import { sendIVRInput } from '../services/api';
import { Link } from 'react-router-dom';

export default function IVRSimulator() {
  const [phone, setPhone] = useState('9876543210');
  const [language, setLanguage] = useState('en');
  const [sessionId, setSessionId] = useState(null);
  const [sessionState, setSessionState] = useState('IDLE');
  const [screenMessage, setScreenMessage] = useState('Press CALL to start simulated IVR toll-free line.');
  const [isCalling, setIsCalling] = useState(false);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);

  const startCall = async () => {
    setIsCalling(true);
    setLoading(true);
    setHistory([]);

    try {
      const res = await sendIVRInput(phone, '', null, language);
      setSessionId(res.sessionId);
      setSessionState(res.sessionState);
      setScreenMessage(res.message);
      setHistory([{ sender: 'IVR System', text: res.message }]);
    } catch (err) {
      setScreenMessage('IVR Service connection error.');
    } finally {
      setLoading(false);
    }
  };

  const pressKeypad = async (digit) => {
    if (!isCalling && digit !== 'CALL') return;
    if (digit === 'CALL') {
      startCall();
      return;
    }
    if (digit === 'END') {
      endCall();
      return;
    }

    setLoading(true);
    setHistory((prev) => [...prev, { sender: 'Farmer Input', text: `Keypad: ${digit}` }]);

    try {
      const res = await sendIVRInput(phone, digit, sessionId, language);
      setSessionState(res.sessionState);
      setScreenMessage(res.message);
      setHistory((prev) => [...prev, { sender: 'IVR System', text: res.message }]);

      if (res.sessionState === 'COMPLETED') {
        setIsCalling(false);
      }
    } catch (err) {
      setScreenMessage('Error processing input.');
    } finally {
      setLoading(false);
    }
  };

  const endCall = () => {
    setIsCalling(false);
    setSessionState('ENDED');
    setScreenMessage('Call ended. Thank you for using Crop Insurance IVR Service.');
    setSessionId(null);
  };

  const keypadButtons = [
    ['1', '2', '3'],
    ['4', '5', '6'],
    ['7', '8', '9'],
    ['*', '0', '#']
  ];

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-amber-900 text-amber-50 rounded-2xl p-6 shadow-md border border-amber-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="inline-flex items-center space-x-1.5 bg-amber-800/80 px-2.5 py-0.5 rounded text-[11px] font-bold text-amber-200 uppercase tracking-wider mb-1">
            <Phone className="w-3.5 h-3.5" />
            <span>Interactive Feature Phone Simulator</span>
          </div>
          <h2 className="text-2xl font-extrabold text-white">IVR Keypad Call Simulation</h2>
          <p className="text-xs text-amber-200 mt-1">
            Tests full IVR state machine without requiring actual telecom integration or smartphones.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <Link
            to="/simulator/sms"
            className="px-4 py-2 bg-amber-800 hover:bg-amber-700 text-white rounded-xl text-xs font-bold transition flex items-center space-x-1"
          >
            <MessageSquare className="w-4 h-4" />
            <span>Check SMS Inbox</span>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-start">
        {/* Handset Frame */}
        <div className="bg-slate-900 p-6 rounded-3xl shadow-2xl border-4 border-slate-700 max-w-sm mx-auto w-full text-slate-100">
          <div className="flex justify-between items-center text-[10px] text-slate-400 font-mono mb-3 px-1">
            <span>TOLL-FREE: 1800-180-2767</span>
            <span className="flex items-center text-emerald-400 font-bold">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse mr-1"></span>
              {isCalling ? 'IN CALL' : 'READY'}
            </span>
          </div>

          {/* LCD Screen Display */}
          <div className="bg-emerald-950/80 border-2 border-emerald-700/60 p-4 rounded-xl shadow-inner min-h-[160px] flex flex-col justify-between text-emerald-300 font-mono space-y-2">
            <div className="flex justify-between items-center text-[10px] text-emerald-400 border-b border-emerald-800/60 pb-1">
              <span>STATE: {sessionState}</span>
              <span>{loading ? 'Processing...' : ''}</span>
            </div>

            <div className="text-xs leading-relaxed text-emerald-100 overflow-y-auto max-h-24">
              <p className="flex items-start space-x-1">
                <Volume2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5 animate-bounce" />
                <span>"{screenMessage}"</span>
              </p>
            </div>

            <div className="text-[10px] text-emerald-400 text-right pt-1 border-t border-emerald-800/60">
              Ph: {phone}
            </div>
          </div>

          {/* Phone Controls & Keypad */}
          <div className="mt-6 space-y-4">
            <div className="flex gap-3">
              {!isCalling ? (
                <button
                  onClick={() => pressKeypad('CALL')}
                  className="flex-1 py-3 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-xl flex items-center justify-center space-x-1 shadow-lg"
                >
                  <Phone className="w-4 h-4" />
                  <span>DIAL IVR CALL</span>
                </button>
              ) : (
                <button
                  onClick={() => pressKeypad('END')}
                  className="flex-1 py-3 bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs rounded-xl flex items-center justify-center space-x-1 shadow-lg"
                >
                  <PhoneOff className="w-4 h-4" />
                  <span>END CALL</span>
                </button>
              )}
            </div>

            {/* 3x4 Numerical Keypad */}
            <div className="grid grid-cols-3 gap-2 pt-2">
              {keypadButtons.flat().map((btn) => (
                <button
                  key={btn}
                  onClick={() => pressKeypad(btn)}
                  disabled={!isCalling || loading}
                  className="h-12 bg-slate-800 hover:bg-slate-700 disabled:opacity-30 text-white font-mono font-bold text-lg rounded-xl shadow border border-slate-700 active:scale-95 transition-all"
                >
                  {btn}
                </button>
              ))}
            </div>

            {/* Settings Phone Input */}
            <div className="pt-2">
              <label className="text-[10px] font-mono text-slate-400 block mb-1">Simulated Caller Phone Number</label>
              <input
                type="text"
                value={phone}
                disabled={isCalling}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full text-xs p-2 rounded bg-slate-800 border border-slate-700 text-emerald-300 font-mono"
              />
            </div>
          </div>
        </div>

        {/* Live Call Transcript / Audit */}
        <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-800 flex items-center">
            <Volume2 className="w-4 h-4 text-amber-600 mr-2" />
            Live IVR Session Transcript Log
          </h3>

          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 h-80 overflow-y-auto space-y-3 font-mono text-xs">
            {history.length === 0 ? (
              <p className="text-slate-400 text-center py-12 italic">Press 'DIAL IVR CALL' to initiate keypad session transcript...</p>
            ) : (
              history.map((h, i) => (
                <div
                  key={i}
                  className={`p-2.5 rounded-lg border ${
                    h.sender === 'IVR System'
                      ? 'bg-amber-50 border-amber-200 text-amber-900'
                      : 'bg-blue-50 border-blue-200 text-blue-900 font-bold'
                  }`}
                >
                  <span className="text-[10px] font-bold uppercase block opacity-70 mb-0.5">{h.sender}</span>
                  <span>{h.text}</span>
                </div>
              ))
            )}
          </div>

          <div className="bg-amber-50 p-3 rounded-xl border border-amber-200 text-[11px] text-amber-800">
            <strong>Keypad Menu Options:</strong>
            <ul className="list-disc list-inside mt-1 space-y-0.5">
              <li>1 = Register new claim</li>
              <li>2 = Check claim status</li>
              <li>3 = Farmer info</li>
              <li>Crops: 1 Paddy, 2 Cotton, 3 Chilli, 4 Maize, 5 Groundnut</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
