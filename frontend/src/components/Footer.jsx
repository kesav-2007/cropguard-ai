import React from 'react';
import { Sprout, Phone, Shield, Heart } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export default function Footer() {
  const { t } = useLanguage();

  return (
    <footer className="bg-slate-900 text-slate-400 text-sm mt-16 border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <div className="flex items-center space-x-2 text-white font-bold text-base mb-3">
              <Sprout className="h-5 w-5 text-agri-400" />
              <span>{t('app_title')}</span>
            </div>
            <p className="text-slate-400 text-xs leading-relaxed">
              Inclusive crop insurance claim verification platform designed for farmers across Andhra Pradesh. Supporting Web apps, IVR keypad phones, SMS, and future GIS/AI analysis.
            </p>
          </div>

          <div>
            <h4 className="text-white font-semibold text-xs uppercase tracking-wider mb-3">
              Farmer Helpline & Access
            </h4>
            <ul className="space-y-2 text-xs">
              <li className="flex items-center space-x-2">
                <Phone className="h-4 w-4 text-agri-400" />
                <span>Simulated IVR Toll-Free: <strong>1800-180-CROP (1800-180-2767)</strong></span>
              </li>
              <li className="flex items-center space-x-2">
                <Shield className="h-4 w-4 text-amber-400" />
                <span>Officer Support: <strong>district-officer@ap.gov.in</strong></span>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="text-white font-semibold text-xs uppercase tracking-wider mb-3">
              Andhra Pradesh Districts Supported
            </h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Eluru, West Godavari, East Godavari, Krishna, Guntur, Anantapur, Kurnool, Chittoor, Visakhapatnam, Prakasam, Srikakulam, Vizianagaram, Kadapa, Nellore.
            </p>
          </div>
        </div>

        <div className="mt-8 pt-6 border-t border-slate-800 flex flex-col sm:flex-row justify-between items-center text-xs text-slate-500">
          <p>{t('footer_text')}</p>
          <p className="mt-2 sm:mt-0 flex items-center">
            Built for Farmers with <Heart className="h-3 w-3 text-red-500 mx-1" /> Phase 1 Prototype
          </p>
        </div>
      </div>
    </footer>
  );
}
