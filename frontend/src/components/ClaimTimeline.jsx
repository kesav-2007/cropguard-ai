import React from 'react';
import { CheckCircle, Clock, ArrowDown, Sparkles } from 'lucide-react';

export default function ClaimTimeline({ currentStatus }) {
  const steps = [
    { key: 'REGISTERED', title: 'Claim Registered', desc: 'Claim received via Web/IVR and stored in database', phase: 'Phase 1 Active' },
    { key: 'UNDER_REVIEW', title: 'Under Initial Review', desc: 'Mandated inspection queued for district agricultural officer', phase: 'Phase 1 Active' },
    { key: 'SATELLITE_ANALYSIS', title: 'Satellite Analysis', desc: 'Sentinel-1/2 SAR & NDVI crop damage spectral detection', phase: 'Phase 3 Future' },
    { key: 'DRONE_VERIFICATION', title: 'Drone Field Verification', desc: 'High-resolution RGB drone imagery validation for ground truth', phase: 'Phase 5 Future' },
    { key: 'OFFICER_REVIEW', title: 'Officer Final Verification', desc: 'Officer evaluation of field reports and damage percentage', phase: 'Phase 1 Active' },
    { key: 'DECISION', title: 'Final Decision', desc: 'Insurance claim approval or rejection', phase: 'Final Status' },
  ];

  const getStepStatus = (stepKey, index) => {
    if (currentStatus === 'REJECTED') {
      if (stepKey === 'DECISION') return 'rejected';
      return index === 0 ? 'completed' : 'pending';
    }
    if (currentStatus === 'APPROVED') {
      return 'completed';
    }

    const statusOrder = [
      'REGISTERED',
      'UNDER_REVIEW',
      'SATELLITE_ANALYSIS',
      'DRONE_VERIFICATION',
      'OFFICER_REVIEW',
      'DECISION'
    ];

    const currentIndex = statusOrder.indexOf(currentStatus);
    if (currentIndex === -1) {
      return index === 0 ? 'active' : 'pending';
    }

    if (index < currentIndex) return 'completed';
    if (index === currentIndex) return 'active';
    return 'pending';
  };

  return (
    <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
      <h3 className="text-base font-bold text-slate-800 mb-6 flex items-center">
        <Clock className="w-5 h-5 text-agri-600 mr-2" />
        Claim Verification Workflow Timeline
      </h3>

      <div className="relative pl-6 sm:pl-8 border-l-2 border-slate-200 space-y-8">
        {steps.map((step, idx) => {
          const status = getStepStatus(step.key, idx);
          const isFuturePhase = step.phase.includes('Future');

          return (
            <div key={step.key} className="relative group">
              {/* Step Circle Marker */}
              <div
                className={`absolute -left-[31px] sm:-left-[39px] top-0 w-8 h-8 rounded-full flex items-center justify-center border-2 transition-all ${
                  status === 'completed'
                    ? 'bg-agri-600 border-agri-600 text-white shadow-md'
                    : status === 'active'
                    ? 'bg-white border-amber-500 text-amber-600 ring-4 ring-amber-100 font-bold'
                    : status === 'rejected'
                    ? 'bg-rose-600 border-rose-600 text-white'
                    : 'bg-slate-100 border-slate-300 text-slate-400'
                }`}
              >
                {status === 'completed' ? (
                  <CheckCircle className="w-5 h-5" />
                ) : (
                  <span className="text-xs">{idx + 1}</span>
                )}
              </div>

              {/* Step Content */}
              <div className="bg-slate-50 p-4 rounded-lg border border-slate-100 hover:border-slate-200 transition-colors">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 mb-1">
                  <h4 className={`text-sm font-bold ${status === 'active' ? 'text-amber-800' : 'text-slate-800'}`}>
                    {step.title}
                  </h4>

                  <span
                    className={`inline-flex items-center text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded ${
                      isFuturePhase
                        ? 'bg-purple-50 text-purple-700 border border-purple-200'
                        : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                    }`}
                  >
                    {isFuturePhase && <Sparkles className="w-2.5 h-2.5 mr-1 text-purple-500" />}
                    {step.phase}
                  </span>
                </div>

                <p className="text-xs text-slate-600 leading-relaxed">{step.desc}</p>

                {status === 'active' && (
                  <div className="mt-2 text-xs font-semibold text-amber-700 flex items-center">
                    <span className="w-2 h-2 rounded-full bg-amber-500 animate-ping mr-2"></span>
                    Current Stage: {currentStatus}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
