import { create } from 'zustand';

const useAppStore = create((set) => ({
  activeView: 'city-waste-map',
  setActiveView: (view) => set({ activeView: view }),

  // Simulation
  isSimulating: false,
  toggleSimulation: () => set(state => ({ isSimulating: !state.isSimulating })),
  simulateTick: () => set(state => {
    if (!state.isSimulating) return {};
    const newAssets = state.assets.map(asset => {
      if (asset.type === 'bin') {
        const fillDelta = Math.random() > 0.3 ? (Math.random() * 3 + 0.5) : -1;
        const newFill = Math.max(0, Math.min(100, asset.fill + fillDelta));
        const newRisk = Math.min(100, Math.round(newFill * 0.9 + (asset.zone === 'Zone A' ? 8 : 0)));
        return { ...asset, fill: Math.round(newFill), risk: newRisk };
      }
      if (asset.type === 'truck' && asset.speed > 0) {
        let dLat = 0, dLon = 0;
        const delta = (asset.speed / 3600) * 0.04;
        if (asset.heading.includes('N')) dLat += delta;
        if (asset.heading.includes('S')) dLat -= delta;
        if (asset.heading.includes('E')) dLon += delta;
        if (asset.heading.includes('W')) dLon -= delta;
        return { ...asset, lat: asset.lat + dLat, lon: asset.lon + dLon };
      }
      return asset;
    });
    return { assets: newAssets };
  }),

  systemStatus: 'operational',
  connectionStatus: 'connected',

  // IoT Sensors
  sensors: [
    { id: 's1', name: 'UltraSonic-A1', type: 'ultrasonic', status: 'active', range: '4m' },
    { id: 's2', name: 'WeightPad-B3', type: 'weight', status: 'active', range: '500kg' },
    { id: 's3', name: 'CCTV-CAM-07', type: 'camera', status: 'active', range: '30m' },
    { id: 's4', name: 'GPS-TRK-12', type: 'gps', status: 'standby', range: 'city' },
    { id: 's5', name: 'EnvSensor-C2', type: 'environmental', status: 'active', range: '50m' },
  ],

  // Alerts
  alerts: [
    { id: 'alert-1', type: 'overflow', severity: 'high', message: 'Bin BIN-003 in Jubilee Hills at 94% capacity — overflow imminent', time: '2 min ago', acknowledged: false },
    { id: 'alert-2', type: 'anomaly', severity: 'medium', message: 'Unusual fill rate spike detected at Banjara Hills cluster', time: '8 min ago', acknowledged: false },
    { id: 'alert-3', type: 'missed_pickup', severity: 'critical', message: 'Scheduled collection missed — Hitech City Zone D', time: '22 min ago', acknowledged: true },
  ],
  unacknowledgedCount: 2,
  acknowledgeAlert: (id) => set((state) => {
    const alerts = state.alerts.map(a => a.id === id ? { ...a, acknowledged: true } : a);
    return { alerts, unacknowledgedCount: alerts.filter(a => !a.acknowledged).length };
  }),
  acknowledgeAllAlerts: () => set((state) => ({
    alerts: state.alerts.map(a => ({ ...a, acknowledged: true })),
    unacknowledgedCount: 0
  })),

  // Assets (Bins + Trucks)
  assets: [
    { id: 'BIN-001', type: 'bin', category: 'general', status: 'active', fill: 82, risk: 78, zone: 'Zone A', label: 'Jubilee Hills #1', lat: 17.4325, lon: 78.4072 },
    { id: 'BIN-002', type: 'bin', category: 'recyclable', status: 'active', fill: 45, risk: 38, zone: 'Zone A', label: 'Road No. 36', lat: 17.4310, lon: 78.4105 },
    { id: 'BIN-003', type: 'bin', category: 'general', status: 'active', fill: 94, risk: 91, zone: 'Zone B', label: 'Banjara Hills #4', lat: 17.4265, lon: 78.4320 },
    { id: 'BIN-004', type: 'bin', category: 'organic', status: 'active', fill: 28, risk: 12, zone: 'Zone C', label: 'Hitech City Main', lat: 17.4485, lon: 78.3810 },
    { id: 'BIN-005', type: 'bin', category: 'hazardous', status: 'active', fill: 67, risk: 72, zone: 'Zone B', label: 'KBR Park Gate', lat: 17.4230, lon: 78.4255 },
    { id: 'BIN-006', type: 'bin', category: 'general', status: 'active', fill: 15, risk: 8, zone: 'Zone D', label: 'Madhapur Junction', lat: 17.4520, lon: 78.3920 },
    { id: 'BIN-007', type: 'bin', category: 'recyclable', status: 'maintenance', fill: 55, risk: 48, zone: 'Zone C', label: 'Gachibowli Circle', lat: 17.4405, lon: 78.3485 },
    { id: 'TRK-001', type: 'truck', status: 'en_route', fill: 35, speed: 25, heading: 'NE', zone: 'Zone A', label: 'Compactor CV-12', lat: 17.4350, lon: 78.4150, capacity: '8 tons' },
    { id: 'TRK-002', type: 'truck', status: 'collecting', fill: 62, speed: 5, heading: 'E', zone: 'Zone B', label: 'Mini Truck MT-07', lat: 17.4280, lon: 78.4290, capacity: '3 tons' },
    { id: 'TRK-003', type: 'truck', status: 'returning', fill: 88, speed: 30, heading: 'S', zone: 'Zone D', label: 'Compactor CV-19', lat: 17.4500, lon: 78.3850, capacity: '8 tons' },
  ],
  dropAsset: (id) => set(state => ({ assets: state.assets.filter(a => a.id !== id) })),

  // Data Fusion
  activeFusionMethod: 'iot_cctv',
  setActiveFusionMethod: (method) => set({ activeFusionMethod: method }),
  fusionSessions: [
    { id: 'FSN-001', method: 'IoT+CCTV', status: 'completed', quality: 94, time: '1.8s' },
    { id: 'FSN-002', method: 'Multi-Sensor', status: 'completed', quality: 89, time: '1.2s' },
    { id: 'FSN-003', method: 'GPS+Schedule', status: 'processing', quality: '-', time: '...' },
    { id: 'FSN-004', method: 'Weather Corr.', status: 'completed', quality: 82, time: '2.4s' },
  ],
  addFusionSession: (session) => set(state => ({ fusionSessions: [session, ...state.fusionSessions] })),
  updateSessionStatus: (id, updates) => set(state => ({
    fusionSessions: state.fusionSessions.map(s => s.id === id ? { ...s, ...updates } : s)
  })),

  // Trend Detection Events
  changeEvents: [
    { id: 'TRD-001', type: 'fill_spike', magnitude: 0.87, severity: 'high', desc: 'Sudden fill rate increase in Jubilee Hills cluster — 3× normal rate after festival', time: '14:23 IST' },
    { id: 'TRD-002', type: 'illegal_dump', magnitude: 0.72, severity: 'medium', desc: 'Potential illegal dumping detected near KBR Park boundary wall via CCTV', time: '13:55 IST' },
    { id: 'TRD-003', type: 'route_deviation', magnitude: 0.65, severity: 'medium', desc: 'Collection truck CV-12 deviated from optimized route — 15 min delay', time: '12:30 IST' },
  ],
  addChangeEvent: (event) => set(state => ({ changeEvents: [event, ...state.changeEvents] })),

  // AI Models
  models: [
    { name: 'wastenet-classifier-v3', version: '3', stage: 'Production', desc: 'YOLOv8 waste classification (organic/recyclable/hazardous/general)', metrics: { accuracy: 0.934, f1: 0.912, fps: 42.5 }, updated: '2024-03-15' },
    { name: 'overflow-predict-lstm', version: '4', stage: 'Production', desc: 'LSTM time-series overflow prediction (6hr lookahead)', metrics: { mae: 4.2, rmse: 6.8, r2: 0.91 }, updated: '2024-03-20' },
    { name: 'route-optimizer-rl', version: '2', stage: 'Production', desc: 'Reinforcement learning route optimization (fuel + time)', metrics: { efficiency: 0.89, fuel_saved: 23.4 }, updated: '2024-03-10' },
    { name: 'dump-detect-yolo', version: '3', stage: 'Production', desc: 'Illegal dumping detection from CCTV feeds', metrics: { mAP50: 0.876, precision: 0.891, recall: 0.862 }, updated: '2024-02-28' },
    { name: 'fill-estimate-cnn', version: '2', stage: 'Staging', desc: 'CNN fill-level estimation from top-view camera', metrics: { mae: 3.1, accuracy: 0.94 }, updated: '2024-03-25' },
    { name: 'odor-risk-xgboost', version: '1', stage: 'Production', desc: 'XGBoost odor/hygiene risk scoring model', metrics: { auc: 0.923, accuracy: 0.887 }, updated: '2024-03-18' },
  ],
  promoteModel: (name) => set(state => ({
    models: state.models.map(m => m.name === name ? { ...m, stage: 'Production' } : m)
  })),
  rollbackModel: (name) => set(state => ({
    models: state.models.map(m => m.name === name ? { ...m, stage: 'Archived', version: Math.max(1, parseInt(m.version) - 1).toString() } : m)
  })),

  // Uncertain Samples
  uncertainSamples: [
    { id: 'US-001', conf: 0.31, predicted: 'recyclable_plastic', reason: 'Transparent container' },
    { id: 'US-002', conf: 0.38, predicted: 'organic_waste', reason: 'Mixed with packaging' },
    { id: 'US-003', conf: 0.42, predicted: 'hazardous_waste', reason: 'Unclear labeling' },
    { id: 'US-004', conf: 0.28, predicted: 'e_waste', reason: 'Partially visible' },
  ],
  resolveSample: (id) => set(state => ({ uncertainSamples: state.uncertainSamples.filter(s => s.id !== id) })),

  // Municipal Reports
  reports: [
    { id: 'RPT-001', title: 'Zone A Weekly Collection Summary', priority: 'ROUTINE', start: '2024-03-20 06:00', end: '2024-03-20 18:00', by: 'WMS-01', collections: 47, overflows: 3, compliance: 94, hasPdf: true },
    { id: 'RPT-002', title: 'Banjara Hills Incident Report', priority: 'PRIORITY', start: '2024-03-19 18:00', end: '2024-03-20 06:00', by: 'WMS-02', collections: 23, overflows: 1, compliance: 87, hasPdf: true },
    { id: 'RPT-003', title: 'City-Wide Monthly Efficiency Audit', priority: 'URGENT', start: '2024-03-01 00:00', end: '2024-03-31 23:59', by: 'WMS-01', collections: 1560, overflows: 45, compliance: 91, hasPdf: false },
  ],
  addReport: (report) => set(state => ({ reports: [report, ...state.reports] })),
  updateReportStatus: (id, updates) => set(state => ({
    reports: state.reports.map(r => r.id === id ? { ...r, ...updates } : r)
  }))
}));

export default useAppStore;
