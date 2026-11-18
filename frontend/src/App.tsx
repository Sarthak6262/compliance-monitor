import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/layout/ProtectedRoute';
import { AppLayout } from './components/layout/AppLayout';

// Auth & Error Pages
import { LoginPage } from './pages/auth/LoginPage';
import { ForbiddenPage } from './pages/error/ForbiddenPage';
import { NotFoundPage } from './pages/error/NotFoundPage';

// Main Application Modules
import { DashboardPage } from './pages/dashboard/DashboardPage';
import { EmployeeListPage } from './pages/employees/EmployeeListPage';
import { EmployeeDetailPage } from './pages/employees/EmployeeDetailPage';
import { DocumentListPage } from './pages/documents/DocumentListPage';
import { DocumentMasterPage } from './pages/documents/DocumentMasterPage';
import { VerificationQueuePage } from './pages/verification/VerificationQueuePage';
import { ComplianceMonitoringPage } from './pages/compliance/ComplianceMonitoringPage';
import { ExpiryManagementPage } from './pages/expiry/ExpiryManagementPage';
import { NotificationsPage } from './pages/notifications/NotificationsPage';
import { ReportsPage } from './pages/reports/ReportsPage';
import { SettingsPage } from './pages/settings/SettingsPage';

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Auth Route */}
          <Route path="/login" element={<LoginPage />} />

          {/* Error Pages */}
          <Route path="/forbidden" element={<ForbiddenPage />} />

          {/* Protected Application Routes */}
          <Route element={<ProtectedRoute />}>
            <Route element={<AppLayout />}>
              {/* Default Redirect to Dashboard */}
              <Route path="/" element={<Navigate to="/dashboard" replace />} />

              {/* Dashboard */}
              <Route path="/dashboard" element={<DashboardPage />} />

              {/* Workforce Directory & Dossier */}
              <Route path="/employees" element={<EmployeeListPage />} />
              <Route path="/employees/:id" element={<EmployeeDetailPage />} />

              {/* Document Repository & Master Registry */}
              <Route path="/documents" element={<DocumentListPage />} />
              <Route
                path="/documents/master"
                element={<DocumentMasterPage />}
              />

              {/* HR Adjudication / Verification Queue */}
              <Route
                path="/verification"
                element={<VerificationQueuePage />}
              />

              {/* Compliance Governance */}
              <Route path="/compliance" element={<ComplianceMonitoringPage />} />

              {/* Expiry Tracking */}
              <Route path="/expiry" element={<ExpiryManagementPage />} />

              {/* Notifications Center */}
              <Route path="/notifications" element={<NotificationsPage />} />

              {/* Executive Reports & Analytics */}
              <Route path="/reports" element={<ReportsPage />} />

              {/* Settings & System Diagnostics */}
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
          </Route>

          {/* Catch-all 404 Route */}
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
