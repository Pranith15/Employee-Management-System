import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import AdminLayout from '../layouts/AdminLayout';
import EmployeeLayout from '../layouts/EmployeeLayout';

// Auth Pages
import WelcomePage from '../pages/auth/WelcomePage';
import AdminLoginPage from '../pages/auth/AdminLoginPage';
import EmployeeLoginPage from '../pages/auth/EmployeeLoginPage';

// Admin Pages
import AdminDashboard from '../pages/admin/AdminDashboard';
import AdminEmployees from '../pages/admin/AdminEmployees';
import AdminLeave from '../pages/admin/AdminLeave';
import AdminPayslips from '../pages/admin/AdminPayslips';
import AdminSettings from '../pages/admin/AdminSettings';

// Employee Pages
import EmployeeDashboard from '../pages/employee/EmployeeDashboard';
import EmployeeAttendance from '../pages/employee/EmployeeAttendance';
import EmployeeLeave from '../pages/employee/EmployeeLeave';
import EmployeePayslips from '../pages/employee/EmployeePayslips';
import EmployeeSettings from '../pages/employee/EmployeeSettings';

// Printable Payslip
import PrintPayslip from '../pages/print/PrintPayslip';

const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center bg-slate-50">Loading...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export default function AppRoutes() {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center bg-slate-50">Loading...</div>;
  }

  const isAdmin = user?.role === 'ADMIN' || user?.role === 'HR';

  return (
    <Routes>
      {/* Public Auth Routes */}
      <Route path="/login" element={!user ? <WelcomePage /> : <Navigate to="/dashboard" replace />} />
      <Route path="/login/admin" element={!user ? <AdminLoginPage /> : <Navigate to="/dashboard" replace />} />
      <Route path="/login/employee" element={!user ? <EmployeeLoginPage /> : <Navigate to="/dashboard" replace />} />

      {/* Printable Payslip Route (Accessible to authorized roles) */}
      <Route
        path="/print/payslips/:id"
        element={
          <ProtectedRoute>
            <PrintPayslip />
          </ProtectedRoute>
        }
      />

      {/* Admin Portal Protected Routes */}
      {isAdmin ? (
        <Route
          element={
            <ProtectedRoute allowedRoles={['ADMIN', 'HR']}>
              <AdminLayout />
            </ProtectedRoute>
          }
        >
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<AdminDashboard />} />
          <Route path="/employees" element={<AdminEmployees />} />
          <Route path="/leave" element={<AdminLeave />} />
          <Route path="/payslips" element={<AdminPayslips />} />
          <Route path="/settings" element={<AdminSettings />} />
        </Route>
      ) : (
        /* Employee Portal Protected Routes */
        <Route
          element={
            <ProtectedRoute allowedRoles={['EMPLOYEE']}>
              <EmployeeLayout />
            </ProtectedRoute>
          }
        >
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<EmployeeDashboard />} />
          <Route path="/attendance" element={<EmployeeAttendance />} />
          <Route path="/leave" element={<EmployeeLeave />} />
          <Route path="/payslips" element={<EmployeePayslips />} />
          <Route path="/settings" element={<EmployeeSettings />} />
        </Route>
      )}

      {/* Fallback */}
      <Route path="*" element={<Navigate to={user ? "/dashboard" : "/login"} replace />} />
    </Routes>
  );
}
