import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  ShieldCheck, ArrowLeft, CheckCircle, AlertCircle, Edit, MapPin, Calendar, User, Satellite, Search, Layers, RefreshCw, Trash2, Activity, Cpu, AlertTriangle, FileText, CheckCircle2, Navigation, Upload, CheckSquare, XCircle, Code, Eye, CreditCard, Phone
} from 'lucide-react';
import {
  getClaim,
  getFarmer,
  updateClaimStatus,
  sendSMS,
  initiateIVRCall,
  saveFieldBoundary,
  getFieldBoundary,
  deleteFieldBoundary,
  searchSatelliteImages,
  getSatelliteImages,
  runNDVIAnalysis,
  runFloodAnalysis,
  getClaimEvidence,
  generateAIAssessment,
  requestDroneVerification,
  getDroneStatus,
  uploadDroneImage,
  getDroneImages,
  processDroneImage,
  getDroneEvidence,
  compareSatelliteAndDrone,
  recordOfficerVerification,
  getOfficerVerification,
  calculatePayout,
  getPayoutCalculation,
  approvePayout,
  getPolicies,
  getClaimAuditTrail,
  createPayment,
  processPayment,
  getClaimPayment
} from '../services/api';
import StatusBadge from '../components/StatusBadge';
import ClaimTimeline from '../components/ClaimTimeline';
import MapPicker from '../components/MapPicker';

const STATUS_OPTIONS = [
  "REGISTERED",
  "UNDER_REVIEW",
  "SATELLITE_ANALYSIS",
  "AI_ASSESSMENT",
  "OFFICER_REVIEW",
  "DRONE_VERIFICATION_REQUESTED",
  "DRONE_IN_PROGRESS",
  "DRONE_EVIDENCE_UPLOADED",
  "DRONE_ANALYSIS",
  "COMBINED_EVIDENCE",
  "FIELD_VERIFICATION",
  "APPROVED",
  "REJECTED"
];

export default function OfficerClaimDetail() {
  const { claimId } = useParams();
  const [claim, setClaim] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Field Boundary state
  const [boundary, setBoundary] = useState(null);
  const [boundaryMsg, setBoundaryMsg] = useState('');

  // Satellite Search state
  const [satelliteParams, setSatelliteParams] = useState({
    beforeStartDate: '2026-07-01',
    beforeEndDate: '2026-08-04',
    afterStartDate: '2026-08-06',
    afterEndDate: '2026-08-20',
    maxCloudPercentage: 30
  });

  const [satelliteResults, setSatelliteResults] = useState(null);
  const [searchingSatellite, setSearchingSatellite] = useState(false);
  const [satelliteMsg, setSatelliteMsg] = useState('');

  // Phase 3 & 3.5 Analysis & Evidence state
  const [evidence, setEvidence] = useState(null);
  const [runningNdvi, setRunningNdvi] = useState(false);
  const [runningFlood, setRunningFlood] = useState(false);

  // AI Assessment state
  const [aiAssessment, setAiAssessment] = useState(null);
  const [generatingAi, setGeneratingAi] = useState(false);
  const [showAiInputJson, setShowAiInputJson] = useState(false);

  // Phase 4 Drone Verification state
  const [droneStatus, setDroneStatus] = useState(null);
  const [droneImages, setDroneImages] = useState([]);
  const [droneEvidence, setDroneEvidence] = useState(null);
  const [droneComparison, setDroneComparison] = useState(null);
  const [requestingDrone, setRequestingDrone] = useState(false);
  const [uploadingDrone, setUploadingDrone] = useState(false);
  const [processingDroneId, setProcessingDroneId] = useState(null);
  const [dronePriority, setDronePriority] = useState('HIGH');
  const [droneReason, setDroneReason] = useState('High resolution orthomosaic validation of localized flood inundation');

  // Phase 5A Verification & Payout state
  const [officerVerification, setOfficerVerification] = useState(null);
  const [payoutCalculation, setPayoutCalculation] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [auditTrail, setAuditTrail] = useState([]);
  const [verAreaAcres, setVerAreaAcres] = useState('');
  const [verDamagePct, setVerDamagePct] = useState('');
  const [verMethod, setVerMethod] = useState('SATELLITE_DRONE_FIELD');
  const [verRemarks, setVerRemarks] = useState('');
  const [submittingVer, setSubmittingVer] = useState(false);
  const [verMsg, setVerMsg] = useState('');

  const [calculatingPayout, setCalculatingPayout] = useState(false);
  const [payoutMsg, setPayoutMsg] = useState('');

  const [approvingPayout, setApprovingPayout] = useState(false);
  const [approveMsg, setApproveMsg] = useState('');

  // Phase 6 Payment state
  const [paymentTx, setPaymentTx] = useState(null);
  const [paymentMsg, setPaymentMsg] = useState('');

  // Status update state
  const [newStatus, setNewStatus] = useState('');
  const [updating, setUpdating] = useState(false);
  const [updateSuccess, setUpdateSuccess] = useState('');
  const [notifyFarmerSms, setNotifyFarmerSms] = useState(true);

  // Voice IVR Call state
  const [callingFarmer, setCallingFarmer] = useState(false);
  const [callStatusMsg, setCallStatusMsg] = useState('');
  const [callSuccess, setCallSuccess] = useState(false);

  const handleCallFarmer = async () => {
    setCallingFarmer(true);
    setCallStatusMsg('');
    setCallSuccess(false);

    try {
      const res = await initiateIVRCall(claimId);
      setCallSuccess(true);
      setCallStatusMsg(res.message || `Automated voice call queued for farmer (${res.maskedPhone}).`);
    } catch (err) {
      setCallSuccess(false);
      const detail = err.response?.data?.detail || err.response?.data?.message || "Unable to initiate voice call. Please try again.";
      setCallStatusMsg(`⚠ Call Failed: ${detail}`);
    } finally {
      setCallingFarmer(false);
    }
  };

  const fetchClaimData = async () => {
    setLoading(true);
    try {
      const data = await getClaim(claimId);
      if (!data.farmer && data.farmer_id) {
        try {
          const fData = await getFarmer(data.farmer_id);
          data.farmer = {
            farmer_id: fData.farmer_id,
            name: fData.name,
            phone: fData.phone,
            district: fData.district,
            mandal: fData.mandal,
            village: fData.village
          };
        } catch (fErr) {}
      }
      setClaim(data);
      setNewStatus(data.status);

      try {
        const boundData = await getFieldBoundary(claimId);
        setBoundary(boundData);
      } catch (err) {
        setBoundary(null);
      }

      try {
        const satImgs = await getSatelliteImages(claimId);
        if (satImgs && satImgs.length > 0) {
          const beforeImg = satImgs.find(img => img.imageType === 'BEFORE');
          const afterImg = satImgs.find(img => img.imageType === 'AFTER');
          setSatelliteResults({
            before: beforeImg,
            after: afterImg,
            availableScenes: satImgs,
            message: 'Loaded satellite imagery metadata from database.'
          });
        }
      } catch (err) {
        setSatelliteResults(null);
      }

      try {
        const evData = await getClaimEvidence(claimId);
        setEvidence(evData);
      } catch (err) {
        setEvidence(null);
      }

      // Load Phase 4 Drone data
      try {
        const drStatus = await getDroneStatus(claimId);
        setDroneStatus(drStatus);
      } catch (err) {}

      try {
        const drImgs = await getDroneImages(claimId);
        setDroneImages(drImgs);
      } catch (err) {}

      try {
        const drEv = await getDroneEvidence(claimId);
        setDroneEvidence(drEv);
      } catch (err) {}

      // Phase 5A Load Verification, Payout, Policies & Audit Trail
      try {
        const verData = await getOfficerVerification(claimId);
        setOfficerVerification(verData);
        setVerAreaAcres(verData.verifiedAffectedAreaAcres);
        setVerDamagePct(verData.verifiedDamagePercent);
        setVerMethod(verData.verificationMethod || 'SATELLITE_DRONE_FIELD');
        setVerRemarks(verData.remarks || '');
      } catch (err) {}

      try {
        const payData = await getPayoutCalculation(claimId);
        setPayoutCalculation(payData);
      } catch (err) {}

      try {
        const pols = await getPolicies();
        setPolicies(pols);
      } catch (err) {}

      try {
        const audit = await getClaimAuditTrail(claimId);
        setAuditTrail(audit);
      } catch (err) {}

      try {
        const pTx = await getClaimPayment(claimId);
        setPaymentTx(pTx);
      } catch (err) {}

    } catch (err) {
      setError(`Failed to load claim '${claimId}'.`);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveVerification = async (e) => {
    e.preventDefault();
    setSubmittingVer(true);
    setVerMsg('');
    try {
      const res = await recordOfficerVerification(claimId, {
        verifiedAffectedAreaAcres: parseFloat(verAreaAcres),
        verifiedDamagePercent: parseFloat(verDamagePct),
        verificationMethod: verMethod,
        remarks: verRemarks
      });
      setOfficerVerification(res);
      setVerMsg('Officer verification saved successfully!');
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
      const audit = await getClaimAuditTrail(claimId);
      setAuditTrail(audit);
    } catch (err) {
      setVerMsg(err.response?.data?.detail || 'Failed to record officer verification.');
    } finally {
      setSubmittingVer(false);
    }
  };

  const handleCalculatePayout = async () => {
    setCalculatingPayout(true);
    setPayoutMsg('');
    try {
      const res = await calculatePayout(claimId);
      setPayoutCalculation(res);
      setPayoutMsg(`Payout calculated: ₹${res.estimatedPayout.toLocaleString('en-IN')}`);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
      const audit = await getClaimAuditTrail(claimId);
      setAuditTrail(audit);
    } catch (err) {
      setPayoutMsg(err.response?.data?.detail || 'Failed to calculate payout.');
    } finally {
      setCalculatingPayout(false);
    }
  };

  const handleApprovePayout = async () => {
    if (!window.confirm("Approve this payout calculation? Claim status will transition to APPROVED.")) return;
    setApprovingPayout(true);
    setApproveMsg('');
    try {
      const res = await approvePayout(claimId, 'OFFICER-AP-001', 'Approved after multi-source evidence verification.');
      setPayoutCalculation(res);
      setApproveMsg('Payout approved by Officer! Claim status updated to APPROVED.');
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
      setNewStatus(updatedClaim.status);
      const audit = await getClaimAuditTrail(claimId);
      setAuditTrail(audit);
    } catch (err) {
      setApproveMsg(err.response?.data?.detail || 'Failed to approve payout.');
    } finally {
      setApprovingPayout(false);
    }
  };

  useEffect(() => {
    fetchClaimData();
  }, [claimId]);

  const handleSaveBoundary = async (geometry, areaAcres) => {
    setBoundaryMsg('');
    try {
      const res = await saveFieldBoundary(claimId, geometry);
      setBoundary(res);
      setBoundaryMsg(`Field boundary polygon saved! Calculated Area: ${res.areaAcres} Acres`);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      setBoundaryMsg(err.response?.data?.detail || 'Failed to save field boundary.');
    }
  };

  const handleDeleteBoundary = async () => {
    if (!window.confirm("Are you sure you want to delete this field boundary?")) return;
    try {
      await deleteFieldBoundary(claimId);
      setBoundary(null);
      setBoundaryMsg('Field boundary deleted.');
    } catch (err) {
      setBoundaryMsg('Failed to delete field boundary.');
    }
  };

  const handleSatelliteSearch = async (e) => {
    e.preventDefault();
    setSearchingSatellite(true);
    setSatelliteMsg('');
    try {
      const res = await searchSatelliteImages(claimId, satelliteParams);
      setSatelliteResults(res);
      setSatelliteMsg(res.message);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Satellite search failed. Ensure field boundary exists.';
      setSatelliteMsg(msg);
    } finally {
      setSearchingSatellite(false);
    }
  };

  const handleRunNDVI = async () => {
    setRunningNdvi(true);
    try {
      await runNDVIAnalysis(claimId);
      const evData = await getClaimEvidence(claimId);
      setEvidence(evData);
    } catch (err) {
      alert(err.response?.data?.detail || "NDVI Analysis failed.");
    } finally {
      setRunningNdvi(false);
    }
  };

  const handleRunFlood = async () => {
    setRunningFlood(true);
    try {
      await runFloodAnalysis(claimId);
      const evData = await getClaimEvidence(claimId);
      setEvidence(evData);
    } catch (err) {
      alert(err.response?.data?.detail || "Flood Analysis failed.");
    } finally {
      setRunningFlood(false);
    }
  };

  const handleGenerateAI = async () => {
    setGeneratingAi(true);
    try {
      const aiRes = await generateAIAssessment(claimId);
      setAiAssessment(aiRes);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      alert(err.response?.data?.detail || "AI Assessment generation failed.");
    } finally {
      setGeneratingAi(false);
    }
  };

  // Phase 4 Drone Handlers
  const handleRequestDrone = async () => {
    setRequestingDrone(true);
    try {
      const res = await requestDroneVerification(claimId, dronePriority, droneReason);
      setDroneStatus(res);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      alert(err.response?.data?.detail || "Drone verification request failed.");
    } finally {
      setRequestingDrone(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploadingDrone(true);
    try {
      await uploadDroneImage(claimId, file);
      const updatedImgs = await getDroneImages(claimId);
      setDroneImages(updatedImgs);
      const drStatus = await getDroneStatus(claimId);
      setDroneStatus(drStatus);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      alert(err.response?.data?.detail || "Drone file upload failed.");
    } finally {
      setUploadingDrone(false);
    }
  };

  const handleProcessDrone = async (imageId) => {
    setProcessingDroneId(imageId);
    try {
      const result = await processDroneImage(claimId, imageId);
      setDroneEvidence(result);
      const updatedImgs = await getDroneImages(claimId);
      setDroneImages(updatedImgs);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      alert(err.response?.data?.detail || "Drone processing failed.");
    } finally {
      setProcessingDroneId(null);
    }
  };

  const handleCompareEvidence = async () => {
    try {
      const comp = await compareSatelliteAndDrone(claimId);
      setDroneComparison(comp);
      const updatedClaim = await getClaim(claimId);
      setClaim(updatedClaim);
    } catch (err) {
      alert(err.response?.data?.detail || "Evidence comparison failed.");
    }
  };

  const handleStatusSubmit = async (e) => {
    e.preventDefault();
    setUpdating(true);
    setUpdateSuccess('');
    setError('');

    try {
      const updated = await updateClaimStatus(claimId, newStatus);
      setClaim(updated);
      setUpdateSuccess(`Claim status successfully updated to: ${updated.status}`);

      if (notifyFarmerSms && updated.farmer) {
        const smsMsg = `Dear Farmer (${updated.farmer.name}), your crop claim ${updated.claim_id} status has been updated to: ${updated.status}.`;
        await sendSMS(updated.farmer.phone, smsMsg);
      }
    } catch (err) {
      setError('Failed to update claim status.');
    } finally {
      setUpdating(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto py-12 text-center text-slate-500">
        Loading claim details...
      </div>
    );
  }

  if (error || !claim) {
    return (
      <div className="max-w-5xl mx-auto py-12 px-4 space-y-4">
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-800 rounded-xl flex items-center space-x-2 text-xs">
          <AlertCircle className="w-5 h-5 text-rose-600" />
          <span>{error || 'Claim not found.'}</span>
        </div>
        <Link to="/officer" className="text-xs text-agri-700 font-bold hover:underline flex items-center">
          <ArrowLeft className="w-4 h-4 mr-1" /> Back to Officer Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto py-6 px-4 space-y-6">
      {/* Top Action Bar */}
      <div className="flex items-center justify-between">
        <Link
          to="/officer"
          className="inline-flex items-center px-3.5 py-2 rounded-xl bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 font-bold text-xs shadow-sm transition"
        >
          <ArrowLeft className="w-4 h-4 mr-1.5" />
          <span>Back to Claims Table</span>
        </Link>

        <StatusBadge status={claim.status} />
      </div>

      {/* Main Claim Detail Card */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-4 border-b border-slate-100 gap-2">
          <div>
            <span className="text-xs text-slate-400 font-mono block">OFFICER INSPECTION FILE</span>
            <h2 className="text-2xl font-extrabold font-mono text-slate-900">{claim.claim_id}</h2>
          </div>

          <div className="text-xs text-slate-500 text-right">
            <span>Filing Date: {claim?.created_at ? new Date(claim.created_at).toLocaleString() : 'Recent'}</span>
          </div>
        </div>

        {/* Farmer Information Box */}
        {claim.farmer && (
          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-3">
            <div className="flex justify-between items-center pb-2 border-b border-slate-200">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600 flex items-center">
                <User className="w-4 h-4 text-agri-600 mr-1.5" />
                Farmer Profile Details
              </h3>

              <button
                type="button"
                onClick={handleCallFarmer}
                disabled={callingFarmer}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-extrabold transition flex items-center space-x-1.5 shadow-sm disabled:opacity-50 ${
                  callSuccess
                    ? 'bg-emerald-100 text-emerald-900 border border-emerald-300'
                    : 'bg-agri-700 hover:bg-agri-800 text-white'
                }`}
              >
                <Phone className={`w-3.5 h-3.5 ${callingFarmer ? 'animate-bounce' : ''}`} />
                <span>
                  {callingFarmer
                    ? 'Calling...'
                    : callSuccess
                    ? '✓ Call Initiated'
                    : '📞 Call Farmer'}
                </span>
              </button>
            </div>

            {callStatusMsg && (
              <div className={`p-2.5 rounded-xl text-xs font-semibold ${callSuccess ? 'bg-emerald-50 text-emerald-900 border border-emerald-200' : 'bg-rose-50 text-rose-800 border border-rose-200'}`}>
                {callStatusMsg}
              </div>
            )}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div>
                <span className="text-slate-400 block">Farmer Name</span>
                <span className="font-bold text-slate-800">{claim.farmer.name}</span>
              </div>
              <div>
                <span className="text-slate-400 block">Farmer ID</span>
                <span className="font-mono font-bold text-slate-800">{claim.farmer.farmer_id}</span>
              </div>
              <div>
                <span className="text-slate-400 block">Phone</span>
                <span className="font-mono font-bold text-slate-800">{claim.farmer.phone}</span>
              </div>
              <div className="sm:col-span-3">
                <span className="text-slate-400 block">Location</span>
                <span className="font-medium text-slate-700">{claim.farmer.village}, {claim.farmer.mandal} Mandal, {claim.farmer.district} District</span>
              </div>
            </div>
          </div>
        )}

        {/* Claim Information Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 text-xs">
          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Land Survey Number</span>
            <span className="font-extrabold text-slate-900 text-sm">{claim.survey_number}</span>
          </div>

          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Crop Type</span>
            <span className="font-extrabold text-slate-900 text-sm">{claim.crop}</span>
          </div>

          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Cultivated Area</span>
            <span className="font-extrabold text-slate-900 text-sm">{claim.cultivated_area_acres} Acres</span>
          </div>

          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Damage Cause</span>
            <span className="font-bold text-amber-800">{claim.damage_type}</span>
          </div>

          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Damage Date</span>
            <span className="font-bold text-slate-800">{claim.damage_date}</span>
          </div>

          <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
            <span className="text-slate-500 block mb-1">Field Centroid Coordinates</span>
            <span className="font-mono text-slate-800">
              {claim.latitude ? `${claim.latitude}, ${claim.longitude}` : 'Not Mapped'}
            </span>
          </div>
        </div>

        {/* SECTION 1: FIELD BOUNDARY MAP */}
        <div className="space-y-3 pt-2">
          <div className="flex justify-between items-center">
            <h3 className="text-base font-bold text-slate-800 flex items-center">
              <Layers className="w-5 h-5 text-agri-600 mr-2" />
              1. Geographic Field Boundary Polygon (GeoJSON)
            </h3>
            {boundary && (
              <button
                onClick={handleDeleteBoundary}
                className="text-xs text-rose-600 font-bold hover:underline flex items-center space-x-1"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Delete Boundary</span>
              </button>
            )}
          </div>

          {boundaryMsg && (
            <div className="p-3 rounded-xl bg-agri-50 border border-agri-200 text-agri-900 text-xs font-semibold">
              {boundaryMsg}
            </div>
          )}

          <MapPicker
            latitude={claim.latitude}
            longitude={claim.longitude}
            existingGeometry={boundary?.geometry}
            onBoundarySave={handleSaveBoundary}
          />
        </div>

        {/* SECTION 2: SATELLITE IMAGERY SEARCH */}
        <div className="space-y-4 pt-4 border-t border-slate-200">
          <h3 className="text-base font-bold text-slate-800 flex items-center">
            <Satellite className="w-5 h-5 text-purple-600 mr-2" />
            2. Copernicus Sentinel-1 / Sentinel-2 Satellite Catalog Search
          </h3>

          {satelliteResults?.status === "SATELLITE_DATA_UNAVAILABLE" && (
            <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-amber-900 text-xs font-extrabold flex items-center space-x-2">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0" />
              <div>
                <span className="block font-bold">LIVE SATELLITE DATA UNAVAILABLE</span>
                <span className="font-normal text-[11px] text-amber-800">{satelliteResults.message}</span>
              </div>
            </div>
          )}

          {satelliteMsg && satelliteResults?.status !== "SATELLITE_DATA_UNAVAILABLE" && (
            <div className="p-3.5 rounded-xl bg-purple-50 border border-purple-200 text-purple-900 text-xs font-semibold flex justify-between items-center">
              <span>{satelliteMsg}</span>
              {satelliteResults?.isDemo && (
                <span className="px-2 py-0.5 rounded bg-amber-200 text-amber-900 text-[10px] font-mono font-bold">
                  DEMO SATELLITE DATA
                </span>
              )}
            </div>
          )}

          <form onSubmit={handleSatelliteSearch} className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-3">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Before Window Start</label>
                <input
                  type="date"
                  value={satelliteParams.beforeStartDate}
                  onChange={(e) => setSatelliteParams({ ...satelliteParams, beforeStartDate: e.target.value })}
                  className="w-full p-2 rounded-lg border border-slate-300 bg-white"
                />
              </div>
              <div>
                <label className="font-bold text-slate-700 block mb-1">Before Window End</label>
                <input
                  type="date"
                  value={satelliteParams.beforeEndDate}
                  onChange={(e) => setSatelliteParams({ ...satelliteParams, beforeEndDate: e.target.value })}
                  className="w-full p-2 rounded-lg border border-slate-300 bg-white"
                />
              </div>
              <div>
                <label className="font-bold text-slate-700 block mb-1">After Window Start</label>
                <input
                  type="date"
                  value={satelliteParams.afterStartDate}
                  onChange={(e) => setSatelliteParams({ ...satelliteParams, afterStartDate: e.target.value })}
                  className="w-full p-2 rounded-lg border border-slate-300 bg-white"
                />
              </div>
              <div>
                <label className="font-bold text-slate-700 block mb-1">After Window End</label>
                <input
                  type="date"
                  value={satelliteParams.afterEndDate}
                  onChange={(e) => setSatelliteParams({ ...satelliteParams, afterEndDate: e.target.value })}
                  className="w-full p-2 rounded-lg border border-slate-300 bg-white"
                />
              </div>
            </div>

            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pt-2 gap-3">
              <div className="flex items-center space-x-2 text-xs">
                <span className="font-bold text-slate-700">Max Cloud Cover:</span>
                <input
                  type="number"
                  min="0"
                  max="100"
                  value={satelliteParams.maxCloudPercentage}
                  onChange={(e) => setSatelliteParams({ ...satelliteParams, maxCloudPercentage: parseFloat(e.target.value) || 0 })}
                  className="w-16 p-1.5 rounded border border-slate-300 bg-white text-center font-mono"
                />
                <span>%</span>
              </div>

              <button
                type="submit"
                disabled={searchingSatellite || !boundary}
                className="px-5 py-2.5 rounded-xl bg-purple-700 hover:bg-purple-800 disabled:opacity-40 text-white font-bold text-xs shadow transition flex items-center space-x-1"
              >
                <Search className="w-4 h-4" />
                <span>{searchingSatellite ? 'Searching Catalog...' : 'Search Satellite Scenes'}</span>
              </button>
            </div>
            {!boundary && (
              <p className="text-[11px] text-amber-700 font-semibold">⚠️ Save a field boundary polygon above to enable satellite search.</p>
            )}
          </form>

          {satelliteResults && satelliteResults.status !== "SATELLITE_DATA_UNAVAILABLE" && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-2">
              <div className="bg-slate-900 text-white rounded-2xl p-5 border border-slate-800 shadow-md space-y-3">
                <div className="flex justify-between items-center border-b border-slate-800 pb-2">
                  <span className="text-xs font-mono font-bold text-emerald-400 uppercase tracking-wider">BEFORE DAMAGE SCENE</span>
                  {satelliteResults.before && (
                    <span className="text-[10px] bg-emerald-950 text-emerald-300 border border-emerald-800 px-2 py-0.5 rounded font-bold">
                      {satelliteResults.before.satellite}
                    </span>
                  )}
                </div>
                {satelliteResults.before ? (
                  <div className="space-y-2 text-xs">
                    <div className="bg-slate-800 p-3 rounded-xl space-y-1">
                      <div className="flex justify-between text-slate-300">
                        <span>Acquisition Date:</span>
                        <span className="font-bold text-white font-mono">{satelliteResults.before.acquisitionDate}</span>
                      </div>
                      <div className="flex justify-between text-slate-300">
                        <span>Cloud Cover:</span>
                        <span className="font-bold text-amber-300">{satelliteResults.before.cloudPercentage}%</span>
                      </div>
                    </div>
                    <div className="bg-slate-800/60 p-2.5 rounded-lg font-mono text-[10px] text-slate-400 break-all">
                      <span className="text-slate-500 block">PRODUCT REF:</span>
                      {satelliteResults.before.imageReference}
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 py-6 text-center italic">No BEFORE satellite scene selected.</p>
                )}
              </div>

              <div className="bg-slate-900 text-white rounded-2xl p-5 border border-slate-800 shadow-md space-y-3">
                <div className="flex justify-between items-center border-b border-slate-800 pb-2">
                  <span className="text-xs font-mono font-bold text-amber-400 uppercase tracking-wider">AFTER DAMAGE SCENE</span>
                  {satelliteResults.after && (
                    <span className="text-[10px] bg-amber-950 text-amber-300 border border-amber-800 px-2 py-0.5 rounded font-bold">
                      {satelliteResults.after.satellite}
                    </span>
                  )}
                </div>
                {satelliteResults.after ? (
                  <div className="space-y-2 text-xs">
                    <div className="bg-slate-800 p-3 rounded-xl space-y-1">
                      <div className="flex justify-between text-slate-300">
                        <span>Acquisition Date:</span>
                        <span className="font-bold text-white font-mono">{satelliteResults.after.acquisitionDate}</span>
                      </div>
                      <div className="flex justify-between text-slate-300">
                        <span>Cloud Cover:</span>
                        <span className="font-bold text-amber-300">{satelliteResults.after.cloudPercentage}%</span>
                      </div>
                    </div>
                    <div className="bg-slate-800/60 p-2.5 rounded-lg font-mono text-[10px] text-slate-400 break-all">
                      <span className="text-slate-500 block">PRODUCT REF:</span>
                      {satelliteResults.after.imageReference}
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 py-6 text-center italic">No AFTER satellite scene selected.</p>
                )}
              </div>
            </div>
          )}
        </div>

        {/* SECTION 3: SATELLITE RASTER CALCULATIONS */}
        <div className="space-y-4 pt-4 border-t border-slate-200">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <h3 className="text-base font-bold text-slate-800 flex items-center">
                <Activity className="w-5 h-5 text-emerald-600 mr-2" />
                3. Satellite Raster Evidence Calculations
              </h3>
              <p className="text-xs text-slate-500">Deterministic geospatial analysis (Sentinel-2 NDVI & Sentinel-1 SAR Flood extents)</p>
            </div>

            <div className="flex gap-2">
              <button
                onClick={handleRunNDVI}
                disabled={runningNdvi || !boundary}
                className="px-4 py-2 bg-emerald-700 hover:bg-emerald-800 disabled:opacity-40 text-white rounded-xl text-xs font-bold shadow flex items-center space-x-1"
              >
                <Activity className="w-3.5 h-3.5" />
                <span>{runningNdvi ? 'Calculating...' : 'Run NDVI Analysis'}</span>
              </button>

              <button
                onClick={handleRunFlood}
                disabled={runningFlood || !boundary}
                className="px-4 py-2 bg-blue-700 hover:bg-blue-800 disabled:opacity-40 text-white rounded-xl text-xs font-bold shadow flex items-center space-x-1"
              >
                <Layers className="w-3.5 h-3.5" />
                <span>{runningFlood ? 'Calculating...' : 'Run Flood Analysis'}</span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Sentinel-2 NDVI Card */}
            <div className="bg-slate-50 p-5 rounded-2xl border border-slate-200 space-y-4">
              <div className="flex justify-between items-center border-b border-slate-200 pb-2">
                <span className="text-xs font-bold text-emerald-800 uppercase tracking-wider">Sentinel-2 NDVI Vegetation Index</span>
                <span className="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-mono font-bold">NDVI = (NIR-RED)/(NIR+RED)</span>
              </div>

              {evidence && evidence.sentinel2 ? (
                <div className="space-y-4 text-xs">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="bg-white p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-400 block text-[11px]">Before NDVI (Mean)</span>
                      <span className="text-xl font-bold text-slate-800">{evidence.sentinel2.meanNdviBefore}</span>
                      <span className="text-[10px] text-slate-400 block">{evidence.sentinel2.beforeDate}</span>
                    </div>

                    <div className="bg-white p-3 rounded-xl border border-slate-200">
                      <span className="text-slate-400 block text-[11px]">After NDVI (Mean)</span>
                      <span className="text-xl font-bold text-slate-800">{evidence.sentinel2.meanNdviAfter}</span>
                      <span className="text-[10px] text-slate-400 block">{evidence.sentinel2.afterDate}</span>
                    </div>
                  </div>

                  <div className="space-y-2 bg-white p-3.5 rounded-xl border border-slate-200">
                    <span className="text-[11px] font-bold text-slate-700 block">Vegetation-condition indicator Comparison Bar Chart</span>
                    <div className="space-y-1.5">
                      <div>
                        <div className="flex justify-between text-[11px] mb-0.5">
                          <span className="text-slate-600">Before Damage: {evidence.sentinel2.meanNdviBefore}</span>
                        </div>
                        <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
                          <div
                            className="bg-emerald-500 h-3 rounded-full"
                            style={{ width: `${Math.min(100, Math.max(0, evidence.sentinel2.meanNdviBefore * 100))}%` }}
                          ></div>
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-[11px] mb-0.5">
                          <span className="text-slate-600">After Damage: {evidence.sentinel2.meanNdviAfter}</span>
                        </div>
                        <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
                          <div
                            className="bg-amber-500 h-3 rounded-full"
                            style={{ width: `${Math.min(100, Math.max(0, evidence.sentinel2.meanNdviAfter * 100))}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>

                    <div className="pt-2 border-t border-slate-100 flex justify-between items-center text-xs">
                      <span className="text-slate-600 font-bold">Relative NDVI Change:</span>
                      <span className={`font-mono font-extrabold px-2 py-0.5 rounded ${evidence.sentinel2.ndviChangePercent < 0 ? 'bg-rose-100 text-rose-800' : 'bg-emerald-100 text-emerald-800'}`}>
                        {evidence.sentinel2.ndviChangePercent}%
                      </span>
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-500 py-6 text-center italic">Click 'Run NDVI Analysis' to process Sentinel-2 bands.</p>
              )}
            </div>

            {/* Sentinel-1 Flood Card */}
            <div className="bg-slate-50 p-5 rounded-2xl border border-slate-200 space-y-4">
              <div className="flex justify-between items-center border-b border-slate-200 pb-2">
                <span className="text-xs font-bold text-blue-800 uppercase tracking-wider">Sentinel-1 SAR Radar Flood Evidence</span>
                <span className="text-[10px] bg-blue-100 text-blue-800 px-2 py-0.5 rounded font-mono font-bold">VV Backscatter</span>
              </div>

              {evidence && evidence.sentinel1 ? (
                <div className="space-y-4 text-xs">
                  <div className="bg-white p-4 rounded-xl border border-slate-200 space-y-3">
                    <div>
                      <span className="text-slate-400 block text-[11px]">Satellite-Detected Water-Affected Area</span>
                      <span className="text-2xl font-extrabold text-blue-900">
                        {evidence.sentinel1.waterAffectedAreaAcres} Acres
                      </span>
                    </div>

                    <div>
                      <div className="flex justify-between text-xs font-bold text-slate-700 mb-1">
                        <span>Percentage of Field with Detected Water Change:</span>
                        <span className="text-blue-700">{evidence.sentinel1.waterAffectedAreaPercent}%</span>
                      </div>
                      <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
                        <div
                          className="bg-blue-600 h-3 rounded-full"
                          style={{ width: `${Math.min(100, Math.max(0, evidence.sentinel1.waterAffectedAreaPercent))}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>

                  <p className="text-[11px] text-slate-500 italic">
                    Prototype satellite water-change indicator (Thresholds: ΔVV &lt; {evidence.sentinel1.thresholds?.changeThresholdDb || -3} dB, VV &lt; {evidence.sentinel1.thresholds?.absoluteThresholdDb || -15} dB).
                  </p>
                </div>
              ) : (
                <p className="text-xs text-slate-500 py-6 text-center italic">Click 'Run Flood Analysis' to process Sentinel-1 SAR backscatter.</p>
              )}
            </div>
          </div>
        </div>

        {/* SECTION 4: HIGH-RESOLUTION DRONE IMAGERY PIPELINE (PHASE 4) */}
        <div className="space-y-5 pt-4 border-t border-slate-200">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <div className="inline-flex items-center space-x-1 text-[11px] font-bold uppercase tracking-wider bg-blue-100 text-blue-800 px-2.5 py-0.5 rounded mb-1">
                <Navigation className="w-3.5 h-3.5" />
                <span>Phase 4 High-Resolution UAV Pipeline</span>
              </div>
              <h3 className="text-base font-extrabold text-slate-900">
                4. Drone Imagery Verification & Georeferenced Evidence
              </h3>
            </div>

            <div className="flex gap-2">
              <button
                onClick={handleRequestDrone}
                disabled={requestingDrone}
                className="px-4 py-2 bg-blue-800 hover:bg-blue-900 disabled:opacity-40 text-white rounded-xl text-xs font-bold shadow flex items-center space-x-1"
              >
                <Navigation className="w-3.5 h-3.5" />
                <span>{requestingDrone ? 'Requesting...' : 'Request Drone Verification'}</span>
              </button>

              <label className="px-4 py-2 bg-indigo-700 hover:bg-indigo-800 text-white rounded-xl text-xs font-bold shadow cursor-pointer flex items-center space-x-1">
                <Upload className="w-3.5 h-3.5" />
                <span>{uploadingDrone ? 'Uploading...' : 'Upload Drone Evidence'}</span>
                <input
                  type="file"
                  accept=".jpg,.jpeg,.png,.tif,.tiff"
                  onChange={handleFileUpload}
                  className="hidden"
                  disabled={uploadingDrone}
                />
              </label>
            </div>
          </div>

          {/* Drone Status Card */}
          {droneStatus && (
            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 text-xs">
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <span className="font-bold text-slate-700">Drone Verification Status:</span>
                  <span className="px-2.5 py-0.5 rounded font-mono font-bold bg-blue-100 text-blue-900">
                    {droneStatus.status}
                  </span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-900">
                    Priority: {droneStatus.priority}
                  </span>
                </div>
                <p className="text-slate-500 text-[11px]">{droneStatus.reason}</p>
              </div>

              <div className="text-[11px] text-slate-400">
                <span>Requested: {new Date(droneStatus.requestedAt).toLocaleString()}</span>
              </div>
            </div>
          )}

          {/* Uploaded Drone Evidence Grid */}
          {droneImages.length > 0 ? (
            <div className="space-y-4">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600">Uploaded Drone Images & Orthomosaics</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {droneImages.map((img) => (
                  <div key={img.id} className="bg-white p-4 rounded-xl border border-slate-200 space-y-3 shadow-sm text-xs">
                    <div className="flex justify-between items-start pb-2 border-b border-slate-100">
                      <div>
                        <span className="font-bold text-slate-800 font-mono block truncate max-w-[200px]">{img.filename}</span>
                        <span className="text-[10px] text-slate-400">{img.fileType} • {(img.fileSize / (1024 * 1024)).toFixed(2)} MB</span>
                      </div>
                      <div className="flex flex-col items-end space-y-1">
                        <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
                          img.fieldOverlapVerified ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' : 'bg-slate-100 text-slate-600'
                        }`}>
                          {img.fieldOverlapVerified ? 'FIELD OVERLAP VERIFIED' : 'NOT_GEOREFERENCED'}
                        </span>
                        {img.isDemo && (
                          <span className="text-[9px] bg-amber-100 text-amber-900 px-1.5 rounded font-mono font-bold">
                            DEMO DRONE DATA
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="space-y-1 text-[11px] text-slate-600">
                      <div className="flex justify-between">
                        <span>Spatial Resolution:</span>
                        <span className="font-mono font-bold text-slate-800">{img.resolutionCm} cm/pixel</span>
                      </div>
                      <div className="flex justify-between">
                        <span>GPS Coordinates:</span>
                        <span className="font-mono text-slate-800">
                          {img.latitude ? `${img.latitude.toFixed(4)}, ${img.longitude.toFixed(4)}` : 'No GPS Metadata'}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>CRS:</span>
                        <span className="font-mono text-slate-800">{img.crs}</span>
                      </div>
                    </div>

                    <div className="pt-2 flex justify-between items-center border-t border-slate-100">
                      <span className={`text-[11px] font-bold ${img.processingStatus === 'PROCESSED' ? 'text-emerald-700' : 'text-slate-500'}`}>
                        Status: {img.processingStatus}
                      </span>

                      <button
                        onClick={() => handleProcessDrone(img.id)}
                        disabled={processingDroneId === img.id}
                        className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-bold text-[11px] shadow transition"
                      >
                        {processingDroneId === img.id ? 'Processing...' : 'Process Image'}
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="bg-slate-50 p-6 rounded-2xl border border-slate-200 text-center text-slate-500 text-xs">
              No drone evidence uploaded yet. Click 'Upload Drone Evidence' to upload high-resolution orthomosaics or photos.
            </div>
          )}

          {/* Extracted Drone Analysis Results */}
          {droneEvidence && (
            <div className="bg-indigo-50/60 p-5 rounded-2xl border border-indigo-200 space-y-4">
              <div className="flex justify-between items-center border-b border-indigo-200 pb-2">
                <span className="text-xs font-bold text-indigo-900 uppercase tracking-wider">High-Resolution Drone Analysis Results</span>
                <span className="text-[10px] bg-indigo-100 text-indigo-800 px-2 py-0.5 rounded font-mono font-bold">RGB vegetation indicator (VGI / ExG)</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
                <div className="bg-white p-3.5 rounded-xl border border-indigo-100 shadow-sm">
                  <span className="text-slate-500 block text-[11px]">Vegetation Indicator Percentage</span>
                  <span className="text-2xl font-extrabold text-emerald-700">{droneEvidence.vegetationPercentage}%</span>
                  {droneEvidence.vegetationAreaAcres && (
                    <span className="text-[11px] text-slate-500 block">{droneEvidence.vegetationAreaAcres} Acres</span>
                  )}
                </div>

                <div className="bg-white p-3.5 rounded-xl border border-indigo-100 shadow-sm">
                  <span className="text-slate-500 block text-[11px]">Potentially Affected Area</span>
                  <span className="text-2xl font-extrabold text-amber-700">{droneEvidence.affectedPercentage}%</span>
                  {droneEvidence.potentiallyAffectedAreaAcres && (
                    <span className="text-[11px] text-slate-500 block">{droneEvidence.potentiallyAffectedAreaAcres} Acres</span>
                  )}
                </div>

                <div className="bg-white p-3.5 rounded-xl border border-indigo-100 shadow-sm">
                  <span className="text-slate-500 block text-[11px]">Prototype Visual Water Indicator</span>
                  <span className="text-2xl font-extrabold text-blue-700">{droneEvidence.waterPercentage}%</span>
                  {droneEvidence.waterIndicatorAreaAcres && (
                    <span className="text-[11px] text-slate-500 block">{droneEvidence.waterIndicatorAreaAcres} Acres</span>
                  )}
                </div>
              </div>

              <div className="flex justify-between items-center text-xs pt-2">
                <span className="text-slate-500 italic">Method: {droneEvidence.analysisMethod}</span>
                <button
                  onClick={handleCompareEvidence}
                  className="px-4 py-2 bg-indigo-800 hover:bg-indigo-900 text-white rounded-xl font-bold shadow text-xs flex items-center space-x-1"
                >
                  <CheckSquare className="w-4 h-4" />
                  <span>Compare Satellite & Drone Evidence</span>
                </button>
              </div>
            </div>
          )}

          {/* Satellite vs Drone Comparison Table */}
          {droneComparison && (
            <div className="bg-slate-900 text-white rounded-2xl p-6 border border-slate-800 space-y-4 shadow-xl">
              <div className="flex justify-between items-center border-b border-slate-800 pb-3">
                <h4 className="text-sm font-extrabold text-slate-100">Cross-Source Satellite vs Drone Evidence Comparison</h4>
                <span className={`px-3 py-1 rounded-full text-xs font-extrabold uppercase ${
                  droneComparison.consistencyRating === 'HIGH_CONSISTENCY' ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500' :
                  droneComparison.consistencyRating === 'MODERATE_CONSISTENCY' ? 'bg-amber-500/20 text-amber-300 border border-amber-500' :
                  'bg-rose-500/20 text-rose-300 border border-rose-500'
                }`}>
                  {droneComparison.consistencyRating}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="bg-slate-800 p-4 rounded-xl space-y-2 border border-slate-700">
                  <span className="font-bold text-purple-300 uppercase tracking-wider block text-[11px]">SATELLITE EVIDENCE (Sentinel-1 / Sentinel-2)</span>
                  <div className="flex justify-between">
                    <span className="text-slate-400">NDVI Relative Change:</span>
                    <span className="font-mono font-bold text-amber-400">{droneComparison.satelliteMetrics.ndviChangePercent}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Satellite Water-Affected Area:</span>
                    <span className="font-mono font-bold text-blue-400">{droneComparison.satelliteMetrics.waterAffectedAreaAcres} Acres ({droneComparison.satelliteMetrics.waterAffectedAreaPercent}%)</span>
                  </div>
                </div>

                <div className="bg-slate-800 p-4 rounded-xl space-y-2 border border-slate-700">
                  <span className="font-bold text-blue-300 uppercase tracking-wider block text-[11px]">DRONE EVIDENCE (5cm Resolution UAV)</span>
                  <div className="flex justify-between">
                    <span className="text-slate-400">RGB Vegetation Indicator:</span>
                    <span className="font-mono font-bold text-emerald-400">{droneComparison.droneMetrics.vegetationPercentage}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Potentially Affected Area:</span>
                    <span className="font-mono font-bold text-amber-400">{droneComparison.droneMetrics.potentiallyAffectedAreaAcres || 'N/A'} Acres ({droneComparison.droneMetrics.affectedPercentage}%)</span>
                  </div>
                </div>
              </div>

              <div className="space-y-1.5 text-xs pt-2">
                <span className="font-bold text-slate-300 block">Comparison Analysis Summary:</span>
                <ul className="space-y-1 text-slate-400">
                  {droneComparison.comparisonSummary.map((b, idx) => (
                    <li key={idx} className="flex items-start">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 mr-2 flex-shrink-0 mt-0.5" />
                      <span>{b}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>

        {/* SECTION 5: GEMINI MULTI-SOURCE AI ASSESSMENT */}
        <div className="space-y-4 pt-4 border-t border-slate-200">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <div className="inline-flex items-center space-x-1 text-[11px] font-bold uppercase tracking-wider bg-purple-100 text-purple-800 px-2.5 py-0.5 rounded mb-1">
                <Cpu className="w-3.5 h-3.5" />
                <span>Multi-Source AI Interpretation Layer (Google Gemini API)</span>
              </div>
              <h3 className="text-base font-extrabold text-slate-900">
                5. Explainable AI Multi-Source Claim Assessment
              </h3>
            </div>

            <button
              onClick={handleGenerateAI}
              disabled={generatingAi || !evidence}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-purple-700 to-indigo-800 hover:from-purple-800 hover:to-indigo-900 disabled:opacity-40 text-white font-extrabold text-xs shadow-md transition flex items-center space-x-1.5"
            >
              <Cpu className="w-4 h-4" />
              <span>{generatingAi ? 'Generating Gemini Report...' : 'Generate Combined AI Assessment'}</span>
            </button>
          </div>

          <div className="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-amber-600 flex-shrink-0" />
              <span className="font-bold">AI-Assisted Assessment — Human Review Required</span>
            </div>
            <span className="text-[10px] text-amber-800 font-mono">Gemini output does NOT set approval status</span>
          </div>

          {aiAssessment ? (
            <div className="bg-slate-900 text-white rounded-2xl p-6 border border-slate-800 shadow-xl space-y-5">
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-4 border-b border-slate-800 gap-3">
                <div className="flex items-center space-x-3">
                  <span className="text-xs text-slate-400 font-bold uppercase">Assessed Severity:</span>
                  <span className={`px-3 py-1 rounded-full text-xs font-extrabold uppercase ${
                    aiAssessment.severity === 'HIGH' ? 'bg-rose-500/20 text-rose-300 border border-rose-500' :
                    aiAssessment.severity === 'MODERATE' ? 'bg-amber-500/20 text-amber-300 border border-amber-500' :
                    'bg-emerald-500/20 text-emerald-300 border border-emerald-500'
                  }`}>
                    {aiAssessment.severity}
                  </span>
                </div>

                <div className="flex items-center space-x-3 text-xs">
                  <span className="text-slate-400 font-bold">Claim Consistency:</span>
                  <span className="font-mono font-bold text-purple-300">{aiAssessment.consistencyWithClaim}</span>
                  <span className="text-slate-500">|</span>
                  <span className="text-slate-400">{aiAssessment.confidenceLabel || 'AI interpretation confidence'}:</span>
                  <span className="font-mono text-emerald-400 font-bold">{(aiAssessment.confidence * 100).toFixed(0)}%</span>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-xs">
                <div className="space-y-2">
                  <h4 className="font-bold text-slate-200 text-xs uppercase tracking-wider">Multi-Source Evidence Summary</h4>
                  <ul className="space-y-1.5 text-slate-300">
                    {aiAssessment.evidenceSummary.map((bullet, idx) => (
                      <li key={idx} className="flex items-start">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 mr-2 flex-shrink-0 mt-0.5" />
                        <span>{bullet}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="space-y-4">
                  <div>
                    <h4 className="font-bold text-slate-200 text-xs uppercase tracking-wider mb-1">Recommended Action</h4>
                    <span className="inline-block px-3 py-1 bg-purple-900/80 text-purple-200 font-mono font-bold rounded-lg border border-purple-700">
                      {aiAssessment.recommendedAction}
                    </span>
                  </div>

                  <div>
                    <h4 className="font-bold text-slate-400 text-xs uppercase tracking-wider mb-1">Data Limitations</h4>
                    <ul className="space-y-1 text-slate-400 text-[11px]">
                      {aiAssessment.limitations.map((lim, idx) => (
                        <li key={idx}>• {lim}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              {/* Raw AI Input Evidence Drawer Toggle */}
              <div className="pt-3 border-t border-slate-800 flex justify-between items-center text-xs">
                <button
                  onClick={() => setShowAiInputJson(!showAiInputJson)}
                  className="text-slate-400 hover:text-purple-300 font-mono text-[11px] flex items-center space-x-1"
                >
                  <Code className="w-3.5 h-3.5" />
                  <span>{showAiInputJson ? 'Hide AI Input Evidence Payload' : 'Inspect Raw AI Input Evidence JSON'}</span>
                </button>
                <span className="text-[10px] text-slate-500 font-mono">Model: {aiAssessment.model}</span>
              </div>

              {showAiInputJson && aiAssessment.aiInputEvidence && (
                <div className="bg-slate-950 p-4 rounded-xl font-mono text-[10px] text-emerald-400 overflow-x-auto border border-slate-800">
                  <pre>{JSON.stringify(aiAssessment.aiInputEvidence, null, 2)}</pre>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-slate-50 p-8 rounded-2xl border border-slate-200 text-center text-slate-500 text-xs">
              Click 'Generate Combined AI Assessment' to request Gemini interpretation of satellite and drone evidence.
            </div>
          )}
        </div>

        {/* SECTION 6: CLAIM VERIFICATION & PAYOUT ENGINE (PHASE 5A) */}
        <div className="space-y-6 pt-6 border-t border-slate-200">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <div className="inline-flex items-center space-x-1 text-[11px] font-bold uppercase tracking-wider bg-emerald-100 text-emerald-800 px-2.5 py-0.5 rounded mb-1">
                <ShieldCheck className="w-3.5 h-3.5" />
                <span>Deterministic Payout Engine (Phase 5A)</span>
              </div>
              <h3 className="text-base font-extrabold text-slate-900">
                6. Officer Claim Verification & Payout Calculation
              </h3>
            </div>
          </div>

          {/* AI Guardrail Warning Banner */}
          <div className="p-3.5 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs flex items-center justify-between shadow-sm">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-amber-600 flex-shrink-0" />
              <span className="font-extrabold">HUMAN AUTHORITY GUARDRAIL:</span>
              <span>Gemini AI provides evidence analysis only. Gemini CANNOT approve claims or calculate payouts.</span>
            </div>
            <span className="text-[10px] bg-amber-200 text-amber-900 px-2 py-0.5 rounded font-mono font-bold">Officer Authority Required</span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* SUBPANEL A: OFFICER FIELD VERIFICATION FORM */}
            <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
              <h4 className="text-xs font-extrabold uppercase tracking-wider text-slate-700 flex items-center">
                <CheckSquare className="w-4 h-4 text-emerald-600 mr-2" />
                Officer Physical & Evidence Verification
              </h4>

              {verMsg && (
                <div className={`p-3 rounded-xl text-xs font-bold ${verMsg.includes('successfully') ? 'bg-emerald-50 border border-emerald-200 text-emerald-800' : 'bg-rose-50 border border-rose-200 text-rose-800'}`}>
                  {verMsg}
                </div>
              )}

              <form onSubmit={handleSaveVerification} className="space-y-4 text-xs">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">
                    Verified Affected Area (Acres):
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max={claim.cultivated_area_acres || claim.cultivatedAreaAcres || 100}
                    value={verAreaAcres}
                    onChange={(e) => setVerAreaAcres(e.target.value)}
                    placeholder={`Max ${claim.cultivated_area_acres || claim.cultivatedAreaAcres || 'N/A'} Acres`}
                    required
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 font-mono text-xs"
                  />
                  <span className="text-[10px] text-slate-400 mt-0.5 block">Insured Claim Area: {claim.cultivated_area_acres || claim.cultivatedAreaAcres} Acres</span>
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">
                    Verified Crop Damage Percentage (%):
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="100"
                    value={verDamagePct}
                    onChange={(e) => setVerDamagePct(e.target.value)}
                    placeholder="e.g. 65.0"
                    required
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 font-mono text-xs"
                  />
                  <span className="text-[10px] text-slate-400 mt-0.5 block">Must be confirmed by officer (0% to 100%)</span>
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">
                    Verification Method:
                  </label>
                  <select
                    value={verMethod}
                    onChange={(e) => setVerMethod(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 text-xs"
                  >
                    <option value="SATELLITE_DRONE_FIELD">Satellite + Drone + Field Inspection</option>
                    <option value="FIELD_INSPECTION_ONLY">Field Ground Inspection Only</option>
                    <option value="SATELLITE_REMOTE_ONLY">Satellite Remote Sensing Only</option>
                    <option value="DRONE_SURVEY_ONLY">UAV Drone Survey Only</option>
                  </select>
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">
                    Officer Field Verification Remarks:
                  </label>
                  <textarea
                    rows={2}
                    value={verRemarks}
                    onChange={(e) => setVerRemarks(e.target.value)}
                    placeholder="Document physical observation evidence, drone findings, satellite index correlation..."
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 focus:ring-2 focus:ring-emerald-500 text-xs"
                  />
                </div>

                <button
                  type="submit"
                  disabled={submittingVer}
                  className="w-full py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-extrabold text-xs shadow transition disabled:opacity-50 flex items-center justify-center space-x-2"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  <span>{submittingVer ? 'Saving Verification...' : 'Save Officer Verification'}</span>
                </button>
              </form>
            </div>

            {/* SUBPANEL B: PAYOUT CALCULATION BREAKDOWN */}
            <div className="bg-slate-900 text-white p-6 rounded-2xl border border-slate-800 shadow-xl space-y-4">
              <div className="flex justify-between items-center pb-3 border-b border-slate-800">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-emerald-400 flex items-center">
                  <FileText className="w-4 h-4 mr-2" />
                  Payout Calculation Breakdown
                </h4>
                {payoutCalculation && (
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-purple-500/20 text-purple-300 border border-purple-500/40 uppercase">
                    {payoutCalculation.calculationStatus}
                  </span>
                )}
              </div>

              {payoutMsg && (
                <div className={`p-3 rounded-xl text-xs font-bold ${payoutMsg.includes('Payout calculated') ? 'bg-emerald-950 border border-emerald-700 text-emerald-300' : 'bg-rose-950 border border-rose-700 text-rose-300'}`}>
                  {payoutMsg}
                </div>
              )}

              {payoutCalculation ? (
                <div className="space-y-4 text-xs">
                  <div className="grid grid-cols-2 gap-3 p-3 bg-slate-950/60 rounded-xl border border-slate-800 font-mono">
                    <div>
                      <span className="text-slate-400 text-[10px] block">Insured Area:</span>
                      <span className="font-bold text-white text-sm">{payoutCalculation.insuredAreaAcres} Acres</span>
                    </div>
                    <div>
                      <span className="text-slate-400 text-[10px] block">Verified Affected Area:</span>
                      <span className="font-bold text-amber-400 text-sm">{payoutCalculation.verifiedAffectedAreaAcres} Acres</span>
                    </div>
                    <div>
                      <span className="text-slate-400 text-[10px] block">Verified Damage %:</span>
                      <span className="font-bold text-amber-400 text-sm">{payoutCalculation.verifiedDamagePercent}%</span>
                    </div>
                    <div>
                      <span className="text-slate-400 text-[10px] block">Sum Insured / Acre:</span>
                      <span className="font-bold text-emerald-400 text-sm">₹{payoutCalculation.sumInsuredPerAcre.toLocaleString('en-IN')}</span>
                    </div>
                  </div>

                  <div className="space-y-2 p-3 bg-slate-950 rounded-xl border border-slate-800 font-mono text-[11px]">
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Total Insured Amount:</span>
                      <span className="font-bold text-white">₹{payoutCalculation.insuredAmount.toLocaleString('en-IN')}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Estimated Eligible Loss:</span>
                      <span className="font-bold text-amber-300">₹{payoutCalculation.estimatedEligibleLoss.toLocaleString('en-IN')}</span>
                    </div>
                    <div className="flex justify-between items-center pt-2 border-t border-slate-800 text-xs">
                      <span className="text-emerald-400 font-bold">Estimated Payout Amount:</span>
                      <span className="font-extrabold text-emerald-400 text-base">₹{payoutCalculation.estimatedPayout.toLocaleString('en-IN')} {payoutCalculation.currency}</span>
                    </div>
                  </div>

                  {/* Formula Explanation */}
                  <div className="p-3 bg-slate-950/40 rounded-xl text-[10px] text-slate-400 space-y-1 font-mono">
                    <p className="text-slate-300 font-bold">Calculation Formulas:</p>
                    <p>• Insured Amount = Insured Area ({payoutCalculation.insuredAreaAcres} Acres) × Sum Insured Rate (₹{payoutCalculation.sumInsuredPerAcre.toLocaleString('en-IN')})</p>
                    <p>• Eligible Loss = Insured Amount × Verified Damage % ({payoutCalculation.verifiedDamagePercent}%)</p>
                    <p>• Estimated Payout = Eligible Loss after policy limits & threshold checks</p>
                  </div>

                  {/* Officer Approval Action */}
                  {approveMsg && (
                    <div className={`p-3 rounded-xl text-xs font-bold ${approveMsg.includes('approved') ? 'bg-emerald-950 border border-emerald-700 text-emerald-300' : 'bg-rose-950 border border-rose-700 text-rose-300'}`}>
                      {approveMsg}
                    </div>
                  )}

                  {payoutCalculation.calculationStatus === 'OFFICER_APPROVED' ? (
                    <div className="p-3 bg-emerald-950/80 border border-emerald-600 rounded-xl text-center text-emerald-300 font-extrabold text-xs flex items-center justify-center space-x-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                      <span>Payout Approved by {payoutCalculation.approvedBy || 'Agricultural Officer'}</span>
                    </div>
                  ) : (
                    <div className="flex gap-3">
                      <button
                        onClick={handleCalculatePayout}
                        disabled={calculatingPayout || !officerVerification}
                        className="flex-1 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-extrabold text-xs shadow transition border border-slate-700 disabled:opacity-40"
                      >
                        {calculatingPayout ? 'Recalculating...' : 'Recalculate Payout'}
                      </button>

                      <button
                        onClick={handleApprovePayout}
                        disabled={approvingPayout || !officerVerification}
                        className="flex-1 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-extrabold text-xs shadow transition disabled:opacity-40 flex items-center justify-center space-x-1.5"
                      >
                        <ShieldCheck className="w-4 h-4" />
                        <span>{approvingPayout ? 'Approving...' : 'Approve Payout'}</span>
                      </button>
                    </div>
                  )}
                </div>
              ) : (
                <div className="space-y-4 text-center py-6 text-slate-400 text-xs">
                  <p>Officer verification record must be saved before calculating payout.</p>
                  <button
                    onClick={handleCalculatePayout}
                    disabled={calculatingPayout || !officerVerification}
                    className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-700 hover:from-emerald-700 hover:to-teal-800 disabled:opacity-40 text-white font-extrabold text-xs shadow transition"
                  >
                    {calculatingPayout ? 'Calculating...' : 'Run Payout Calculation'}
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* SUBPANEL C: AUDIT TRAIL TABLE */}
          {auditTrail && auditTrail.length > 0 && (
            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-3">
              <h4 className="text-xs font-extrabold uppercase tracking-wider text-slate-700 flex items-center">
                <Activity className="w-4 h-4 text-indigo-600 mr-2" />
                Claim Audit Log Trail
              </h4>

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 font-bold uppercase text-[10px]">
                      <th className="py-2 px-3">Action</th>
                      <th className="py-2 px-3">Actor ID</th>
                      <th className="py-2 px-3">Role</th>
                      <th className="py-2 px-3">Previous → New Status</th>
                      <th className="py-2 px-3">Version</th>
                      <th className="py-2 px-3">Timestamp</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 font-mono text-[11px]">
                    {auditTrail.map((ev) => (
                      <tr key={ev.id} className="hover:bg-slate-50">
                        <td className="py-2 px-3 font-bold text-slate-800">{ev.action}</td>
                        <td className="py-2 px-3 text-slate-600">{ev.actorId}</td>
                        <td className="py-2 px-3 text-slate-500">{ev.actorRole}</td>
                        <td className="py-2 px-3 text-purple-700">
                          {ev.previousStatus ? `${ev.previousStatus} → ${ev.newStatus}` : ev.newStatus}
                        </td>
                        <td className="py-2 px-3 text-slate-600">{ev.calculationVersion || '—'}</td>
                        <td className="py-2 px-3 text-slate-500">{new Date(ev.createdAt).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* SECTION 7: PAYMENT MANAGEMENT PANEL */}
          <div className="bg-slate-900 text-slate-100 p-6 rounded-2xl border border-slate-800 shadow-md space-y-4">
            <div className="flex justify-between items-center pb-3 border-b border-slate-800">
              <h4 className="text-sm font-extrabold uppercase tracking-wider text-emerald-400 flex items-center">
                <CreditCard className="w-4.5 h-4.5 mr-2 text-emerald-400" />
                7. Direct Benefit Transfer Payment Management (Phase 6)
              </h4>
              <span className="text-[10px] font-mono bg-emerald-950 border border-emerald-700 text-emerald-300 px-2.5 py-1 rounded-full font-bold">
                SIMULATED PAYMENT — NO REAL MONEY TRANSFERRED
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs font-mono">
              <div>
                <span className="text-slate-400 block text-[10px]">Approved Payout Amount:</span>
                <span className="font-extrabold text-emerald-400 text-sm">
                  {payoutCalculation ? `₹${payoutCalculation.estimatedPayout.toLocaleString('en-IN')}` : 'Pending Approval'}
                </span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Payment Transaction Status:</span>
                <span className="font-extrabold text-amber-400 text-sm">
                  {paymentTx ? paymentTx.status : (claim.status.includes('PAYMENT') ? claim.status : 'NOT INITIATED')}
                </span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Simulated Transaction ID:</span>
                <span className="font-extrabold text-slate-200 text-sm">
                  {paymentTx?.transactionReference || '—'}
                </span>
              </div>
            </div>

            {paymentMsg && (
              <div className={`p-3 rounded-xl text-xs font-bold ${paymentMsg.includes('PROCESSED') || paymentMsg.includes('Created') ? 'bg-emerald-950 border border-emerald-700 text-emerald-300' : 'bg-rose-950 border border-rose-700 text-rose-300'}`}>
                {paymentMsg}
              </div>
            )}

            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              {(!paymentTx || paymentTx.status === 'PAYMENT_PENDING') && (
                <button
                  onClick={async () => {
                    setPaymentMsg('');
                    try {
                      const res = await createPayment(claim.claim_id);
                      setPaymentTx(res);
                      setPaymentMsg(`Payment transaction ${res.paymentId} initialized (PAYMENT_PENDING).`);
                      fetchClaimData();
                    } catch (e) {
                      setPaymentMsg(e.response?.data?.detail || 'Failed to create payment.');
                    }
                  }}
                  disabled={!payoutCalculation || (payoutCalculation.calculationStatus !== 'OFFICER_APPROVED' && claim.status !== 'APPROVED')}
                  className="flex-1 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-extrabold text-xs shadow border border-slate-700 disabled:opacity-40 transition"
                >
                  1. Create Payment Transaction
                </button>
              )}

              <button
                onClick={async () => {
                  setPaymentMsg('');
                  try {
                    const res = await processPayment(claim.claim_id);
                    setPaymentTx(res);
                    setPaymentMsg(`Payment processed successfully! Transaction Ref: ${res.transactionReference}`);
                    fetchClaimData();
                  } catch (e) {
                    setPaymentMsg(e.response?.data?.detail || 'Payment processing failed.');
                  }
                }}
                disabled={paymentTx?.status === 'PAYMENT_PROCESSED' || (!paymentTx && payoutCalculation?.calculationStatus !== 'OFFICER_APPROVED' && claim.status !== 'APPROVED')}
                className="flex-1 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-extrabold text-xs shadow disabled:opacity-40 transition flex items-center justify-center space-x-1.5"
              >
                <ShieldCheck className="w-4 h-4" />
                <span>{paymentTx?.status === 'PAYMENT_PROCESSED' ? 'Payment Processed (Completed)' : '2. Process Simulated Payment'}</span>
              </button>
            </div>
          </div>
        </div>

        {/* SECTION 7: OFFICER DECISION & STATUS TRANSITION */}
        <div className="bg-amber-50/60 rounded-2xl p-6 border border-amber-200 space-y-4 pt-4">
          <h3 className="text-sm font-bold text-amber-900 flex items-center">
            <Edit className="w-4 h-4 text-amber-700 mr-2" />
            6. Officer Final Decision & Status Transition Control
          </h3>

          {updateSuccess && (
            <div className="p-3 rounded-xl bg-emerald-100 border border-emerald-300 text-emerald-900 text-xs font-bold flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-emerald-700" />
              <span>{updateSuccess}</span>
            </div>
          )}

          <form onSubmit={handleStatusSubmit} className="space-y-4">
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
              <select
                value={newStatus}
                onChange={(e) => setNewStatus(e.target.value)}
                className="flex-1 px-4 py-2.5 text-xs font-bold rounded-xl border border-amber-300 bg-white focus:ring-2 focus:ring-amber-500"
              >
                {STATUS_OPTIONS.map((st) => (
                  <option key={st} value={st}>{st}</option>
                ))}
              </select>

              <button
                type="submit"
                disabled={updating || newStatus === claim.status}
                className="px-6 py-2.5 rounded-xl bg-amber-700 hover:bg-amber-800 text-white font-bold text-xs shadow transition disabled:opacity-50"
              >
                {updating ? 'Updating...' : 'Update Status'}
              </button>
            </div>

            <div className="flex items-center space-x-2 text-xs text-amber-900">
              <input
                type="checkbox"
                id="notifySms"
                checked={notifyFarmerSms}
                onChange={(e) => setNotifyFarmerSms(e.target.checked)}
                className="rounded border-amber-400 text-amber-600 focus:ring-amber-500"
              />
              <label htmlFor="notifySms" className="cursor-pointer font-medium">
                Dispatch automated SMS receipt notification to farmer's mobile number
              </label>
            </div>
          </form>
        </div>

        {/* Claim Timeline */}
        <ClaimTimeline currentStatus={claim.status} />
      </div>
    </div>
  );
}
