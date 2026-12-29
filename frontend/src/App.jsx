import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import DashboardLayout from './layouts/DashboardLayout';
import CityWasteMap from './views/CityWasteMap';
import WasteAnalytics from './views/WasteAnalytics';
import DecisionBoard from './views/DecisionBoard';
import DataFusion from './views/DataFusion';
import AIModels from './views/AIModels';
import MunicipalReports from './views/MunicipalReports';

function App() {
  return (
    <>
      <Toaster 
        position="top-right" 
        toastOptions={{
          style: {
            background: 'var(--bg-elevated)',
            color: 'var(--text-primary)',
            border: '1px solid var(--border-primary)',
            fontSize: '13px',
          },
          success: { iconTheme: { primary: 'var(--accent-success)', secondary: 'black' } },
          error: { iconTheme: { primary: 'var(--accent-danger)', secondary: 'black' } },
        }} 
      />
      <BrowserRouter>
        <Routes>
          <Route element={<DashboardLayout />}>
            <Route path="/" element={<Navigate to="/map" replace />} />
            <Route path="/map" element={<CityWasteMap />} />
            <Route path="/analytics" element={<WasteAnalytics />} />
            <Route path="/decisions" element={<DecisionBoard />} />
            <Route path="/fusion" element={<DataFusion />} />
            <Route path="/models" element={<AIModels />} />
            <Route path="/reports" element={<MunicipalReports />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </>
  );
}

export default App;
