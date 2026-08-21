import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { LanguageProvider } from './i18n/LanguageContext';
import { AuthProvider } from './context/AuthContext';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import Home from './pages/Home';
import Login from './pages/Login';
import AdminDashboard from './pages/AdminDashboard';
import FarmerRegister from './pages/FarmerRegister';
import SubmitClaim from './pages/SubmitClaim';
import ClaimStatus from './pages/ClaimStatus';
import FarmerDashboard from './pages/FarmerDashboard';
import IVRSimulator from './pages/IVRSimulator';
import SMSSimulator from './pages/SMSSimulator';
import OfficerDashboard from './pages/OfficerDashboard';
import OfficerClaimDetail from './pages/OfficerClaimDetail';
import ClaimReportView from './pages/ClaimReportView';

export default function App() {
  return (
    <AuthProvider>
      <LanguageProvider>
        <Router>
          <div className="flex flex-col min-h-screen bg-slate-50 text-slate-900">
            <Navbar />
            <main className="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<FarmerRegister />} />
                <Route path="/claim/new" element={<SubmitClaim />} />
                <Route path="/claim/status" element={<ClaimStatus />} />
                <Route path="/claim/:claimId/report" element={<ClaimReportView />} />
                <Route path="/farmer/dashboard" element={<FarmerDashboard />} />
                <Route path="/simulator/ivr" element={<IVRSimulator />} />
                <Route path="/simulator/sms" element={<SMSSimulator />} />
                <Route path="/officer" element={<OfficerDashboard />} />
                <Route path="/officer/claims/:claimId" element={<OfficerClaimDetail />} />
                <Route path="/admin" element={<AdminDashboard />} />
              </Routes>
            </main>
            <Footer />
          </div>
        </Router>
      </LanguageProvider>
    </AuthProvider>
  );
}
