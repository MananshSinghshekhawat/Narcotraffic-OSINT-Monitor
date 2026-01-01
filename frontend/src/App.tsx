import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Login from './components/Login';
import InvestigatorDashboard from './components/InvestigatorDashboard';
import SuspiciousAccountDetail from './components/SuspiciousAccountDetail';
import NetworkGraphScreen from './components/NetworkGraphScreen';
import CaseManagementScreen from './components/CaseManagementScreen';
import AlertManagementScreen from './components/AlertManagementScreen';
import Signup from './components/Signup';
import ForgotPassword from './components/ForgotPassword';
import './App.css';

// Create a query client
const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="App">
          <Routes>
            <Route path="/" element={<Login />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/dashboard" element={<InvestigatorDashboard />} />
            <Route path="/account/:id" element={<SuspiciousAccountDetail />} />
            <Route path="/network" element={<NetworkGraphScreen />} />
            <Route path="/cases" element={<CaseManagementScreen />} />
            <Route path="/alerts" element={<AlertManagementScreen />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
