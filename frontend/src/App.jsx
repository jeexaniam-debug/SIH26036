import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './hooks/useAuth';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import OfflineSimulator from './components/OfflineSimulator';

// Pages
import Login from './pages/Login';
import OwnerDashboard from './pages/owner/Dashboard';
import AddInstrument from './pages/owner/AddInstrument';
import NewApplication from './pages/owner/NewApplication';
import CertificateView from './pages/owner/CertificateView';
import OfficerDashboard from './pages/officer/Dashboard';
import OfficerInspection from './pages/officer/Inspection';
import ValidationResult from './pages/officer/ValidationResult';
import AdminDashboard from './pages/admin/Dashboard';
import PublicVerify from './pages/public/Verify';

const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();
  if (loading) return <div style={{ padding: '2rem', color: '#94a3b8' }}>Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to="/login" replace />;
  return children;
};

function AppContent() {
  const { user } = useAuth();
  const [showSimulator, setShowSimulator] = useState(false);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Navbar toggleOfflineSimulator={() => setShowSimulator(!showSimulator)} />
      
      <div style={{ display: 'flex', flex: 1, maxWidth: '1400px', width: '100%', margin: '0 auto' }}>
        {user && <Sidebar />}
        <main style={{ flex: 1, padding: user ? '2rem' : 0 }}>
          <Routes>
            <Route path="/login" element={<Login />} />
            
            {/* Public Verification Route (NO AUTH REQUIRED) */}
            <Route path="/verify/:token" element={<PublicVerify />} />

            {/* Owner Routes */}
            <Route path="/dashboard" element={<ProtectedRoute allowedRoles={['OWNER']}><OwnerDashboard /></ProtectedRoute>} />
            <Route path="/instruments" element={<ProtectedRoute allowedRoles={['OWNER']}><OwnerDashboard /></ProtectedRoute>} />
            <Route path="/instruments/new" element={<ProtectedRoute allowedRoles={['OWNER']}><AddInstrument /></ProtectedRoute>} />
            <Route path="/applications" element={<ProtectedRoute allowedRoles={['OWNER']}><OwnerDashboard /></ProtectedRoute>} />
            <Route path="/applications/new" element={<ProtectedRoute allowedRoles={['OWNER']}><NewApplication /></ProtectedRoute>} />
            <Route path="/certificates/:id" element={<ProtectedRoute><CertificateView /></ProtectedRoute>} />

            {/* Officer Routes */}
            <Route path="/officer/dashboard" element={<ProtectedRoute allowedRoles={['OFFICER']}><OfficerDashboard /></ProtectedRoute>} />
            <Route path="/officer/applications" element={<ProtectedRoute allowedRoles={['OFFICER']}><OfficerDashboard /></ProtectedRoute>} />
            <Route path="/officer/inspection/:id" element={<ProtectedRoute allowedRoles={['OFFICER']}><OfficerInspection /></ProtectedRoute>} />
            <Route path="/officer/validation/:id" element={<ProtectedRoute allowedRoles={['OFFICER']}><ValidationResult /></ProtectedRoute>} />

            {/* Admin Routes */}
            <Route path="/admin/dashboard" element={<ProtectedRoute allowedRoles={['ADMIN']}><AdminDashboard /></ProtectedRoute>} />
            <Route path="/admin/certificates" element={<ProtectedRoute allowedRoles={['ADMIN']}><AdminDashboard /></ProtectedRoute>} />

            {/* Default Catch-all */}
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        </main>
      </div>

      {showSimulator && <OfflineSimulator onClose={() => setShowSimulator(false)} />}
    </div>
  );
}

export function App() {
  return (
    <Router>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </Router>
  );
}

export default App;
