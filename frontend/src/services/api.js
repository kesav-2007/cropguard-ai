import axios from 'axios';

const getApiBaseUrl = () => {
  const envUrl = import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL;
  if (envUrl && envUrl.trim()) {
    let clean = envUrl.trim().replace(/\/+$/, '');
    if (!clean.endsWith('/api')) {
      clean = `${clean}/api`;
    }
    return clean;
  }
  return 'https://cropguard-ai-zckw.onrender.com/api';
};

export const API_BASE_URL = getApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('cropguard_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Phase 6 Authentication & Admin APIs
export const loginUser = async (username, password) => {
  const response = await api.post('/auth/login', { username, password });
  return response.data;
};

export const registerUserAccount = async (userData) => {
  const response = await api.post('/auth/register', userData);
  return response.data;
};

export const getCurrentUserProfile = async () => {
  const response = await api.get('/auth/me');
  return response.data;
};

export const getAdminUsers = async () => {
  const response = await api.get('/admin/users');
  return response.data;
};

export const createAdminUser = async (userData) => {
  const response = await api.post('/admin/users', userData);
  return response.data;
};

export const getAdminPayments = async () => {
  const response = await api.get('/admin/payments');
  return response.data;
};

export const getAdminAuditLogs = async () => {
  const response = await api.get('/admin/audit-logs');
  return response.data;
};

export const registerFarmer = async (farmerData) => {
  const response = await api.post('/farmers', farmerData);
  return response.data;
};

export const getFarmer = async (farmerId) => {
  const response = await api.get(`/farmers/${farmerId}`);
  return response.data;
};

export const createClaim = async (claimData) => {
  const response = await api.post('/claims', claimData);
  return response.data;
};

export const getClaim = async (claimId) => {
  const response = await api.get(`/claims/${claimId}`);
  return response.data;
};

export const getFarmerClaims = async (farmerId) => {
  const response = await api.get(`/farmers/${farmerId}/claims`);
  return response.data;
};

export const sendIVRInput = async (phone, input, sessionId = null, language = 'en') => {
  const response = await api.post('/ivr/session', {
    phone,
    input,
    sessionId,
    language
  });
  return response.data;
};

export const initiateIVRCall = async (claimId) => {
  const response = await api.post(`/ivr/call/${claimId}`);
  return response.data;
};

export const getIVRCallStatus = async (claimId) => {
  const response = await api.get(`/ivr/call/${claimId}/status`);
  return response.data;
};

export const sendSMS = async (phone, message) => {
  const response = await api.post('/sms/send', { phone, message });
  return response.data;
};

export const getSMSHistory = async (phone) => {
  const response = await api.get(`/sms/${phone}`);
  return response.data;
};

export const getAllSMS = async () => {
  const response = await api.get('/sms');
  return response.data;
};

export const getOfficerClaims = async (params = {}) => {
  const response = await api.get('/officer/claims', { params });
  return response.data;
};

export const getOfficerStats = async () => {
  const response = await api.get('/officer/stats');
  return response.data;
};

export const updateClaimStatus = async (claimId, newStatus) => {
  const response = await api.patch(`/claims/${claimId}/status`, { status: newStatus });
  return response.data;
};

// Phase 2 Field Boundary APIs
export const saveFieldBoundary = async (claimId, geometry) => {
  const response = await api.post(`/claims/${claimId}/field-boundary`, { geometry });
  return response.data;
};

export const getFieldBoundary = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/field-boundary`);
  return response.data;
};

export const deleteFieldBoundary = async (claimId) => {
  const response = await api.delete(`/claims/${claimId}/field-boundary`);
  return response.data;
};

// Phase 2 Satellite Imagery APIs
export const searchSatelliteImages = async (claimId, searchParams) => {
  const response = await api.post(`/claims/${claimId}/satellite/search`, searchParams);
  return response.data;
};

export const getSatelliteImages = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/satellite/images`);
  return response.data;
};

// Phase 3 & 3.5 Satellite Analysis & AI APIs
export const runNDVIAnalysis = async (claimId) => {
  const response = await api.post(`/claims/${claimId}/analysis/ndvi`);
  return response.data;
};

export const runFloodAnalysis = async (claimId) => {
  const response = await api.post(`/claims/${claimId}/analysis/flood`);
  return response.data;
};

export const getClaimEvidence = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/analysis/evidence`);
  return response.data;
};

export const generateAIAssessment = async (claimId) => {
  const response = await api.post(`/claims/${claimId}/analysis/ai`);
  return response.data;
};

export const getClaimReport = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/analysis/report`);
  return response.data;
};

// Phase 4 Drone Verification Pipeline APIs
export const requestDroneVerification = async (claimId, priority = 'MEDIUM', reason = '') => {
  const response = await api.post(`/claims/${claimId}/drone/request`, { priority, reason });
  return response.data;
};

export const getDroneStatus = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/drone`);
  return response.data;
};

export const uploadDroneImage = async (claimId, file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post(`/claims/${claimId}/drone/upload`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return response.data;
};

export const getDroneImages = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/drone/images`);
  return response.data;
};

export const processDroneImage = async (claimId, imageId) => {
  const response = await api.post(`/claims/${claimId}/drone/process/${imageId}`);
  return response.data;
};

export const getDroneEvidence = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/drone/evidence`);
  return response.data;
};

export const compareSatelliteAndDrone = async (claimId) => {
  const response = await api.post(`/claims/{claimId}/drone/compare`.replace('{claimId}', claimId));
  return response.data;
};

// Phase 5A Policy & Payout Engine APIs
export const getPolicies = async () => {
  const response = await api.get('/policies');
  return response.data;
};

export const recordOfficerVerification = async (claimId, verificationData) => {
  const response = await api.post(`/claims/${claimId}/verification`, verificationData);
  return response.data;
};

export const getOfficerVerification = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/verification`);
  return response.data;
};

export const calculatePayout = async (claimId, policyId = null) => {
  const params = policyId ? { policy_id: policyId } : {};
  const response = await api.post(`/claims/${claimId}/payout/calculate`, null, { params });
  return response.data;
};

export const getPayoutCalculation = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/payout`);
  return response.data;
};

export const approvePayout = async (claimId, officerId = 'OFFICER-AP-001', approvalRemarks = '') => {
  const response = await api.post(`/claims/${claimId}/payout/approve`, { officerId, approvalRemarks });
  return response.data;
};

export const getClaimAuditTrail = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/audit-trail`);
  return response.data;
};

// Phase 5B Reports & Farmer Communication APIs
export const getFarmerClaimStatus = async (claimId) => {
  const response = await api.get(`/farmer/claims/${claimId}/status`);
  return response.data;
};

export const getClaimReportPdfUrl = (claimId) => {
  return `${API_BASE_URL}/claims/${claimId}/report/pdf`;
};

// Phase 6 Payment Simulation APIs
export const initiatePayment = async (claimId, paymentMethod = 'SIMULATED_DIRECT_BENEFIT_TRANSFER') => {
  const response = await api.post(`/claims/${claimId}/payment/initiate`, { paymentMethod });
  return response.data;
};

export const createPayment = async (claimId, paymentMethod = 'SIMULATED_DIRECT_BENEFIT_TRANSFER') => {
  const response = await api.post(`/claims/${claimId}/payment/create`, { paymentMethod });
  return response.data;
};

export const processPayment = async (claimId) => {
  const response = await api.post(`/claims/${claimId}/payment/process`);
  return response.data;
};

export const getClaimPayment = async (claimId) => {
  const response = await api.get(`/claims/${claimId}/payment`);
  return response.data;
};

export const retryPayment = async (paymentId) => {
  const response = await api.post(`/payments/${paymentId}/retry`);
  return response.data;
};

export const cancelPayment = async (paymentId) => {
  const response = await api.post(`/payments/${paymentId}/cancel`);
  return response.data;
};

export const getPaymentReceiptPdfUrl = (claimId) => {
  return `${API_BASE_URL}/claims/${claimId}/payment/receipt`;
};

export const runCompleteVerificationFlow = async (claimId) => {
  try {
    await runNDVIAnalysis(claimId);
  } catch (err) {
    console.warn("NDVI analysis note:", err);
  }
  try {
    await runFloodAnalysis(claimId);
  } catch (err) {
    console.warn("Flood analysis note:", err);
  }
  try {
    await getClaimEvidence(claimId);
  } catch (err) {
    console.warn("Evidence retrieval note:", err);
  }
  try {
    await generateAIAssessment(claimId);
  } catch (err) {
    console.warn("AI assessment note:", err);
  }
  return await getClaimReport(claimId);
};

export default api;
