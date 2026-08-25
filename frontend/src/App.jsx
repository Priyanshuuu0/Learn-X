import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Layout } from './components/layout/Layout';

// Pages
import { Landing } from './pages/Landing';
import { Login } from './pages/Login';
import { StudentDashboard } from './pages/StudentDashboard';
import { Assessment } from './pages/Assessment';
import { Results } from './pages/Results';
import { Diagnosis } from './pages/Diagnosis';
import { PersonalizedLearning } from './pages/PersonalizedLearning';
import { Retest } from './pages/Retest';
import { Improvement } from './pages/Improvement';
import { TeacherDashboard } from './pages/TeacherDashboard';
import { TeacherStudentDetail } from './pages/TeacherStudentDetail';

// Protected Route Wrapper
const ProtectedRoute = ({ children, requiredRole }) => {
  const { user, loading } = useAuth();

  if (loading) return null;

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to={user.role === 'teacher' ? '/teacher/dashboard' : '/student/dashboard'} replace />;
  }

  return children;
};

export const App = () => {
  return (
    <AuthProvider>
      <Router>
        <Layout>
          <Routes>
            {/* Public */}
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<Login />} />

            {/* Student Routes */}
            <Route
              path="/student/dashboard"
              element={
                <ProtectedRoute requiredRole="student">
                  <StudentDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/assessment"
              element={
                <ProtectedRoute requiredRole="student">
                  <Assessment />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/results"
              element={
                <ProtectedRoute requiredRole="student">
                  <Results />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/diagnosis"
              element={
                <ProtectedRoute requiredRole="student">
                  <Diagnosis />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/learning"
              element={
                <ProtectedRoute requiredRole="student">
                  <PersonalizedLearning />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/retest"
              element={
                <ProtectedRoute requiredRole="student">
                  <Retest />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/improvement"
              element={
                <ProtectedRoute requiredRole="student">
                  <Improvement />
                </ProtectedRoute>
              }
            />

            {/* Teacher Routes */}
            <Route
              path="/teacher/dashboard"
              element={
                <ProtectedRoute requiredRole="teacher">
                  <TeacherDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/teacher/students"
              element={
                <ProtectedRoute requiredRole="teacher">
                  <TeacherDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/teacher/student/:studentId"
              element={
                <ProtectedRoute requiredRole="teacher">
                  <TeacherStudentDetail />
                </ProtectedRoute>
              }
            />
            <Route
              path="/teacher/concepts"
              element={
                <ProtectedRoute requiredRole="teacher">
                  <TeacherDashboard />
                </ProtectedRoute>
              }
            />

            {/* Fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Layout>
      </Router>
    </AuthProvider>
  );
};
