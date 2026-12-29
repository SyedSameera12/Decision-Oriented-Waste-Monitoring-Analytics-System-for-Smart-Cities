import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// Bins
export const listBins = (params) => api.get('/bins/', { params });
export const getBin = (id) => api.get(`/bins/${id}`);
export const getBinHistory = (id, hours) => api.get(`/bins/${id}/history`, { params: { hours } });

// Trucks / Fleet
export const listTrucks = (params) => api.get('/fleet/', { params });
export const getTruckRoute = (id) => api.get(`/fleet/${id}/route`);
export const getFleetSummary = () => api.get('/fleet/summary');

// Waste Classification
export const classifyWaste = (file) => {
  const form = new FormData();
  form.append('file', file);
  return api.post('/classify/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } });
};
export const getClassificationHistory = (params) => api.get('/classify/history', { params });

// Data Fusion
export const runFusion = (data) => api.post('/fusion/run', data);
export const listFusionSessions = (params) => api.get('/fusion/sessions', { params });
export const getFusionAlgorithms = () => api.get('/fusion/algorithms');

// Overflow Prediction
export const getOverflowPredictions = () => api.get('/predictions/overflow');
export const getZoneRisk = (zoneId) => api.get(`/predictions/zone/${zoneId}`);
export const getActionRecommendations = () => api.get('/predictions/actions');
export const getAnomalies = () => api.get('/predictions/anomalies');

// Trend Detection
export const runTrendDetection = (data) => api.post('/trends/detect', data);
export const listTrendEvents = (params) => api.get('/trends/events', { params });

// Geospatial
export const getZoneBoundaries = () => api.get('/geospatial/zones');
export const spatialQuery = (data) => api.post('/geospatial/query', data);

// AI Models
export const listModels = () => api.get('/models/');
export const getUncertainSamples = () => api.get('/models/uncertain-samples');
export const getPerformanceCurves = () => api.get('/models/performance-curves');

// Reports
export const generateReport = (data) => api.post('/reports/generate', data);
export const listReports = () => api.get('/reports/');

// Quality
export const getFusionMetrics = () => api.get('/quality/fusion-metrics');
export const getSensorHealth = () => api.get('/quality/sensor-health');

// Health
export const healthCheck = () => api.get('/health');
export const systemInfo = () => api.get('/system/info');

export default api;
