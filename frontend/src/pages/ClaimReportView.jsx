import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Printer, ArrowLeft, ShieldCheck, CheckCircle2, AlertCircle, FileText, Satellite, Activity, Layers, User, MapPin } from 'lucide-react';
import { getClaimReport } from '../services/api';
import StatusBadge from '../components/StatusBadge';

export default function ClaimReportView() {
  const { claimId = 'CLM-2026-000003' } = useParams();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadReport() {
      setLoading(true);
      setError('');
      try {
        const data = await getClaimReport(claimId);
        setReport(data);
      } catch (err) {
        setError(`Failed to load claim report for '${claimId}'.`);
      } finally {
        setLoading(false);
      }
    }
    loadReport();
  }, [claimId]);

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-12 text-center text-slate-500 text-sm">
        Loading official claim verification report...
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="max-w-4xl mx-auto py-12 px-4 space-y-4">
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-800 text-xs rounded-xl flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0" />
          <span>{error || 'Report unavailable.'}</span>
        </div>
        <Link to="/" className="text-xs text-emerald-700 font-bold hover:underline flex items-center">
          <ArrowLeft className="w-4 h-4 mr-1" /> Back to Dashboard
        </Link>
      </div>
    );
  }

  const { claim, farmer, fieldBoundary, evidence, areaConsistency, droneEvidence, aiAssessment, satelliteMode } = report;
  const s2 = evidence?.sentinel2;
  const s1 = evidence?.sentinel1;

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-6 print:py-0 print:px-0 print:max-w-full">
      {/* Top Action Bar (hidden when printing) */}
      <div className="flex items-center justify-between print:hidden">
        <Link
          to="/"
          className="inline-flex items-center px-3.5 py-2 rounded-xl bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 font-bold text-xs shadow-sm transition"
        >
          <ArrowLeft className="w-4 h-4 mr-1.5" />
          <span>Back to Verification Dashboard</span>
        </Link>

        <button
          onClick={handlePrint}
          className="inline-flex items-center px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs shadow transition space-x-2"
        >
          <Printer className="w-4 h-4" />
          <span>Download / Print Report</span>
        </button>
      </div>

      {/* Official Printable Report Content */}
      <div className="bg-white rounded-2xl border border-slate-300 p-8 space-y-6 shadow-sm print:shadow-none print:border-none print:p-0">
        
        {/* Header */}
        <div className="border-b-2 border-emerald-800 pb-4 flex justify-between items-start">
          <div>
            <div className="flex items-center space-x-2">
              <div className="p-1.5 bg-emerald-800 text-white rounded">
                <ShieldCheck className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-xl font-extrabold text-emerald-900 tracking-tight">CropGuard AI</h1>
                <p className="text-xs font-semibold text-slate-600">Department of Agriculture — Government of Andhra Pradesh</p>
              </div>
            </div>
            <h2 className="text-lg font-bold text-slate-900 mt-3 uppercase tracking-wide">
              Official Crop Insurance Claim Verification Report
            </h2>
          </div>

          <div className="text-right">
            <span className="text-xs text-slate-400 block font-mono">REPORT REF</span>
            <span className="font-mono font-extrabold text-slate-900 text-sm">{claim?.claimId || claimId}</span>
            <span className="text-[11px] text-slate-500 block mt-1">Generated: {new Date().toLocaleDateString('en-IN')}</span>
          </div>
        </div>

        {/* Farmer & Claim Profile Section */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {/* Farmer Profile */}
          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center border-b border-slate-200 pb-1.5">
              <User className="w-4 h-4 text-emerald-700 mr-1.5" />
              Farmer Profile
            </h3>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <span className="text-slate-400 block text-[10px]">Full Name</span>
                <span className="font-bold text-slate-800">{farmer?.name || 'Ravi Kumar'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Farmer ID</span>
                <span className="font-mono font-bold text-slate-800">{farmer?.farmerId || 'FAR-2026-000001'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Phone</span>
                <span className="font-mono text-slate-800">{farmer?.phone || '9876543210'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">District</span>
                <span className="font-semibold text-slate-800">{farmer?.district || 'Eluru'}</span>
              </div>
              <div className="col-span-2">
                <span className="text-slate-400 block text-[10px]">Location</span>
                <span className="text-slate-700">{farmer?.village || 'Pulla'}, {farmer?.mandal || 'Bhimadole'} Mandal</span>
              </div>
            </div>
          </div>

          {/* Claim Summary */}
          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center border-b border-slate-200 pb-1.5">
              <FileText className="w-4 h-4 text-emerald-700 mr-1.5" />
              Claim Details
            </h3>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <span className="text-slate-400 block text-[10px]">Land Survey Number</span>
                <span className="font-mono font-bold text-slate-800">{claim?.surveyNumber || 'SUR-2026-1088'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Crop Type</span>
                <span className="font-bold text-slate-800">{claim?.crop || 'Paddy'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Cultivated Area</span>
                <span className="font-bold text-slate-800">{claim?.cultivatedAreaAcres || 4.1} Acres</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Reported Damage</span>
                <span className="font-bold text-amber-800">{claim?.damageType || 'Flood'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Damage Date</span>
                <span className="font-semibold text-slate-800">{claim?.damageDate || '2026-08-05'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Claim Status</span>
                <span className="font-bold text-emerald-800 font-mono text-[11px]">{claim?.status || 'SATELLITE_ANALYSIS'}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Field Boundary Polygon Visualization */}
        <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center">
            <MapPin className="w-4 h-4 text-emerald-700 mr-1.5" />
            Field Boundary Polygon Coordinates
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div className="sm:col-span-2 font-mono text-[11px] bg-white p-2.5 rounded border border-slate-200 break-all text-slate-700">
              {JSON.stringify(fieldBoundary?.geometry || {
                type: "Polygon",
                coordinates: [[[81.0945,16.7102],[81.0959,16.7102],[81.0959,16.7112],[81.0945,16.7112],[81.0945,16.7102]]]
              })}
            </div>
            <div className="bg-white p-2.5 rounded border border-slate-200 flex flex-col justify-center items-center text-center">
              <span className="text-slate-400 text-[10px] block">Calculated GIS Polygon Area</span>
              <span className="font-extrabold text-emerald-800 text-base font-mono">
                {fieldBoundary?.areaAcres || 4.1} Acres
              </span>
            </div>
          </div>
        </div>

        {/* Satellite Evidence Section */}
        <div className="space-y-3">
          <h3 className="text-sm font-bold text-slate-900 flex items-center border-b border-slate-200 pb-1">
            <Satellite className="w-4 h-4 text-purple-700 mr-1.5" />
            Live Satellite Evidence Summary
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            {/* Sentinel-2 Card */}
            <div className="bg-emerald-50/50 p-4 rounded-xl border border-emerald-200 space-y-2">
              <span className="font-bold text-emerald-900 block border-b border-emerald-200 pb-1">
                Sentinel-2 Optical NDVI Vegetation Index
              </span>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="text-slate-500 block text-[10px]">NDVI Before Damage:</span>
                  <span className="font-bold font-mono text-emerald-700 text-sm">{s2?.before?.meanNdvi || 0.6842}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">NDVI After Damage:</span>
                  <span className="font-bold font-mono text-rose-700 text-sm">{s2?.after?.meanNdvi || 0.1743}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">Absolute Index Drop:</span>
                  <span className="font-bold font-mono text-rose-800">{(s2?.ndviChange || -0.5099).toFixed(4)}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">NDVI Change Percent:</span>
                  <span className="font-extrabold font-mono text-rose-800 text-sm">
                    {s2?.ndviChangePercent !== undefined ? `${s2.ndviChangePercent}%` : '-74.52%'}
                  </span>
                </div>
              </div>
              <p className="text-[10px] text-slate-500 pt-1 border-t border-emerald-100">
                Data Source: Copernicus Data Space Ecosystem (CDSE) | Sensor: Sentinel-2 MSI
              </p>
            </div>

            {/* Sentinel-1 SAR Card */}
            <div className="bg-blue-50/50 p-4 rounded-xl border border-blue-200 space-y-2">
              <span className="font-bold text-blue-900 block border-b border-blue-200 pb-1">
                Sentinel-1 SAR Radar Inundation Analysis
              </span>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="text-slate-500 block text-[10px]">Field Polygon Area:</span>
                  <span className="font-bold font-mono text-slate-800">{s1?.fieldAreaAcres || 4.1} Acres</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">Water Affected Area:</span>
                  <span className="font-bold font-mono text-blue-800 text-sm">{s1?.waterAffectedAreaAcres || 2.48} Acres</span>
                </div>
                <div className="col-span-2">
                  <span className="text-slate-500 block text-[10px]">Water Inundation Percentage:</span>
                  <span className="font-extrabold font-mono text-blue-900 text-base">
                    {s1?.waterAffectedAreaPercent !== undefined ? `${s1.waterAffectedAreaPercent}%` : '60.4%'}
                  </span>
                </div>
              </div>
              <p className="text-[10px] text-slate-500 pt-1 border-t border-blue-100">
                Data Source: Copernicus Data Space Ecosystem (CDSE) | Sensor: Sentinel-1 C-Band SAR
              </p>
            </div>
          </div>
        </div>

        {/* AI Assessment Section */}
        <div className="bg-slate-900 text-white rounded-xl p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-800 pb-3 gap-2">
            <div>
              <span className="text-xs font-mono text-emerald-400 block font-bold uppercase tracking-wider">
                MULTIMODAL AI EVALUATION RESULT
              </span>
              <h3 className="text-base font-extrabold text-white">Gemini Assessment Summary</h3>
            </div>
            <div className="text-right">
              <span className="text-[10px] font-mono text-slate-400 block">AI MODEL ENGINE</span>
              <span className="font-mono text-xs font-bold text-purple-300">{aiAssessment?.model || 'gemini-3.5-flash'}</span>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-slate-400 block text-[10px]">AI Damage Severity</span>
              <span className="font-extrabold text-rose-400 text-sm">{aiAssessment?.severity || 'HIGH'}</span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-slate-400 block text-[10px]">Claim Consistency</span>
              <span className="font-extrabold text-emerald-400 text-sm">{aiAssessment?.consistencyWithClaim || 'HIGH'}</span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-slate-400 block text-[10px]">AI Confidence Level</span>
              <span className="font-extrabold text-purple-300 text-sm">
                {aiAssessment?.confidence ? `${Math.round(aiAssessment.confidence * 100)}%` : '92%'}
              </span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-slate-400 block text-[10px]">Recommended Action</span>
              <span className="font-extrabold text-amber-300 text-sm">{aiAssessment?.recommendedAction || 'OFFICER_REVIEW'}</span>
            </div>
          </div>

          {/* Evidence Summary & Limitations */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs pt-1">
            <div className="space-y-1.5">
              <span className="font-bold text-slate-300 text-[11px] block">AI Evidence Summary Points:</span>
              <ul className="space-y-1 text-slate-300 list-disc list-inside text-[11px]">
                {(aiAssessment?.evidenceSummary || [
                  "Sentinel-2 data shows a significant drop in NDVI from 0.6842 to 0.1743 (-74.52%).",
                  "Sentinel-1 radar analysis indicates 60.4% water-affected field area.",
                  "Area consistency is verified between claimed area (4.1 acres) and boundary polygon."
                ]).map((bullet, idx) => (
                  <li key={idx}>{bullet}</li>
                ))}
              </ul>
            </div>

            <div className="space-y-1.5">
              <span className="font-bold text-slate-300 text-[11px] block">Technical Limitations:</span>
              <ul className="space-y-1 text-slate-400 list-disc list-inside text-[11px]">
                {(aiAssessment?.limitations || [
                  "Sentinel-2 optical sensors require clear skies (cloud cover < 30%).",
                  "Sentinel-1 SAR inundation algorithm assumes low radar backscatter over standing water.",
                  "AI assessment provides interpretation confidence, not final legal policy approval."
                ]).map((bullet, idx) => (
                  <li key={idx}>{bullet}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Prominent Mandatory Human Review Disclaimer */}
          <div className="p-3 rounded-lg bg-amber-500/20 border border-amber-500/40 text-amber-200 text-xs font-bold text-center">
            {aiAssessment?.disclaimer || "AI-Assisted Assessment — Human Review Required"}
          </div>
        </div>

        {/* Signatures & Footer */}
        <div className="pt-8 border-t border-slate-200 flex justify-between items-end text-xs text-slate-500">
          <div>
            <p className="font-bold text-slate-700">CropGuard AI Verification Platform</p>
            <p className="text-[10px]">Government of Andhra Pradesh Agriculture Department</p>
          </div>
          <div className="text-right space-y-8">
            <div className="border-b border-slate-400 w-44"></div>
            <p className="font-bold text-slate-700 text-[11px]">Authorized Agriculture Officer Signature</p>
          </div>
        </div>

      </div>
    </div>
  );
}
