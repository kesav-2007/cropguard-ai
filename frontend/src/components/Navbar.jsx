import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Sprout, Phone, MessageSquare, ShieldCheck, UserCheck, FilePlus, Search, Menu, X, Globe, LogIn, LogOut, User, Shield } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { lang, setLang, t } = useLanguage();
  const { user, logout, isAuthenticated } = useAuth();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const location = useLocation();

  const navLinks = [
    { path: '/', label: t('home'), icon: Sprout },
    { path: '/register', label: t('register_farmer'), icon: UserCheck },
    { path: '/claim/new', label: t('submit_claim'), icon: FilePlus },
    { path: '/claim/status', label: t('claim_status'), icon: Search },
    { path: '/farmer/dashboard', label: t('farmer_dashboard'), icon: Sprout },
    { path: '/officer', label: t('officer_dashboard'), icon: ShieldCheck },
    { path: '/simulator/ivr', label: 'IVR Simulator', icon: Phone },
    { path: '/simulator/sms', label: 'SMS Inbox', icon: MessageSquare },
  ];

  if (user?.role === 'ADMIN') {
    navLinks.push({ path: '/admin', label: 'Admin Portal', icon: Shield });
  }

  const isActive = (path) => location.pathname === path;

  return (
    <header className="bg-emerald-900 text-white shadow-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand Logo */}
          <Link to="/" className="flex items-center space-x-3">
            <div className="p-2 bg-emerald-600 rounded-lg shadow-inner">
              <Sprout className="h-6 w-6 text-white" />
            </div>
            <div>
              <span className="font-bold text-lg leading-none tracking-tight block text-emerald-100">
                {t('app_title')}
              </span>
              <span className="text-xs text-emerald-300 hidden sm:block">
                Government of Andhra Pradesh
              </span>
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-1">
            {navLinks.map((link) => {
              const Icon = link.icon;
              return (
                <Link
                  key={link.path}
                  to={link.path}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors flex items-center space-x-1.5 ${
                    isActive(link.path)
                      ? 'bg-emerald-800 text-white border-b-2 border-emerald-400'
                      : 'text-emerald-100 hover:bg-emerald-800 hover:text-white'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{link.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* User Auth & Simulators & Language Selector */}
          <div className="hidden lg:flex items-center space-x-3">
            <div className="flex bg-emerald-950 p-1 rounded-lg text-xs space-x-1">
              <Link
                to="/simulator/ivr"
                className={`px-2 py-1 rounded flex items-center space-x-1 ${
                  isActive('/simulator/ivr') ? 'bg-amber-600 text-white' : 'text-amber-300 hover:text-white'
                }`}
              >
                <Phone className="h-3 w-3" />
                <span>IVR</span>
              </Link>
              <Link
                to="/simulator/sms"
                className={`px-2 py-1 rounded flex items-center space-x-1 ${
                  isActive('/simulator/sms') ? 'bg-blue-600 text-white' : 'text-blue-300 hover:text-white'
                }`}
              >
                <MessageSquare className="h-3 w-3" />
                <span>SMS</span>
              </Link>
            </div>

            {/* Language dropdown */}
            <div className="flex items-center space-x-1 bg-emerald-800 px-2 py-1 rounded-md text-xs">
              <Globe className="h-3.5 w-3.5 text-emerald-300" />
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value)}
                className="bg-transparent text-white focus:outline-none cursor-pointer"
              >
                <option value="en" className="bg-slate-800 text-white">English</option>
                <option value="te" className="bg-slate-800 text-white">తెలుగు (Telugu)</option>
                <option value="hi" className="bg-slate-800 text-white">हिंदी (Hindi)</option>
              </select>
            </div>

            {/* Authentication state badge & button */}
            {isAuthenticated ? (
              <div className="flex items-center space-x-2 bg-emerald-800/80 px-2.5 py-1 rounded-lg text-xs">
                <User className="h-4 w-4 text-emerald-200" />
                <span className="font-semibold">{user?.name?.split(' ')[0]}</span>
                <span className="bg-emerald-700 px-1.5 py-0.5 rounded text-[10px] uppercase font-mono tracking-wide text-emerald-200">
                  {user?.role}
                </span>
                <button
                  onClick={logout}
                  title="Sign Out"
                  className="p-1 hover:text-red-300 transition-colors ml-1"
                >
                  <LogOut className="h-4 w-4" />
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold flex items-center space-x-1 transition-colors"
              >
                <LogIn className="h-3.5 w-3.5" />
                <span>Sign In</span>
              </Link>
            )}
          </div>

          {/* Mobile Menu Button */}
          <div className="lg:hidden flex items-center space-x-2">
            {!isAuthenticated ? (
              <Link to="/login" className="px-2.5 py-1 bg-emerald-600 text-xs font-medium rounded text-white">
                Login
              </Link>
            ) : (
              <button onClick={logout} className="p-1 text-emerald-200 hover:text-white">
                <LogOut className="h-5 w-5" />
              </button>
            )}
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 rounded-md text-emerald-200 hover:text-white hover:bg-emerald-800 focus:outline-none"
            >
              {isMobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Drawer Menu */}
      {isMobileMenuOpen && (
        <div className="lg:hidden bg-emerald-950 px-2 pt-2 pb-4 space-y-1 border-t border-emerald-800">
          {navLinks.map((link) => {
            const Icon = link.icon;
            return (
              <Link
                key={link.path}
                to={link.path}
                onClick={() => setIsMobileMenuOpen(false)}
                className={`block px-3 py-2 rounded-md text-base font-medium flex items-center space-x-2 ${
                  isActive(link.path)
                    ? 'bg-emerald-800 text-white font-semibold'
                    : 'text-emerald-200 hover:bg-emerald-900 hover:text-white'
                }`}
              >
                <Icon className="h-5 w-5" />
                <span>{link.label}</span>
              </Link>
            );
          })}

          {/* Mobile Language Selector */}
          <div className="pt-2 border-t border-emerald-900 px-3 flex items-center justify-between text-xs text-emerald-200">
            <span className="flex items-center space-x-1">
              <Globe className="h-4 w-4 text-emerald-400" />
              <span>Language</span>
            </span>
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value)}
              className="bg-emerald-900 text-white p-1 rounded font-medium focus:outline-none"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు (Telugu)</option>
              <option value="hi">हिंदी (Hindi)</option>
            </select>
          </div>
        </div>
      )}
    </header>
  );
}
