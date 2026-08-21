import React from 'react';
import { Clock, Search, Satellite, Plane, ShieldCheck, CheckCircle2, XCircle } from 'lucide-react';

export default function StatusBadge({ status }) {
  const configs = {
    REGISTERED: {
      label: 'Registered',
      bg: 'bg-blue-100 text-blue-800 border-blue-200',
      icon: Clock
    },
    UNDER_REVIEW: {
      label: 'Under Review',
      bg: 'bg-amber-100 text-amber-800 border-amber-200',
      icon: Search
    },
    SATELLITE_ANALYSIS: {
      label: 'Satellite Analysis',
      bg: 'bg-purple-100 text-purple-800 border-purple-200',
      icon: Satellite
    },
    DRONE_VERIFICATION: {
      label: 'Drone Verification',
      bg: 'bg-indigo-100 text-indigo-800 border-indigo-200',
      icon: Plane
    },
    OFFICER_REVIEW: {
      label: 'Officer Review',
      bg: 'bg-orange-100 text-orange-800 border-orange-200',
      icon: ShieldCheck
    },
    APPROVED: {
      label: 'Approved',
      bg: 'bg-emerald-100 text-emerald-800 border-emerald-200',
      icon: CheckCircle2
    },
    REJECTED: {
      label: 'Rejected',
      bg: 'bg-rose-100 text-rose-800 border-rose-200',
      icon: XCircle
    }
  };

  const config = configs[status] || {
    label: status || 'Unknown',
    bg: 'bg-slate-100 text-slate-800 border-slate-200',
    icon: Clock
  };

  const Icon = config.icon;

  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold border ${config.bg}`}>
      <Icon className="w-3.5 h-3.5 mr-1" />
      {config.label}
    </span>
  );
}
