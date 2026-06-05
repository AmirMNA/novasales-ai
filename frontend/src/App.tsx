import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Layout from './components/common/Layout';
import DashboardPage from './pages/DashboardPage';
import LeadsPage from './pages/LeadsPage';
import LeadDetailPage from './pages/LeadDetailPage';
import ChatPage from './pages/ChatPage';
import MeetingsPage from './pages/MeetingsPage';
import OutboundPage from './pages/OutboundPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';

const queryClient = new QueryClient();

// Simple auth check component
const PrivateRoute = ({ children }: { children: React.ReactNode }) => {
  // const token = localStorage.getItem('token');
  // For demo purposes, if no token, we still allow access or we can redirect
  // return token ? <Layout>{children}</Layout> : <Navigate to="/login" />;
  return <Layout>{children}</Layout>;
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          
          <Route path="/" element={<PrivateRoute><DashboardPage /></PrivateRoute>} />
          <Route path="/leads" element={<PrivateRoute><LeadsPage /></PrivateRoute>} />
          <Route path="/leads/:id" element={<PrivateRoute><LeadDetailPage /></PrivateRoute>} />
          <Route path="/leads/:id/conversation" element={<PrivateRoute><ChatPage /></PrivateRoute>} />
          <Route path="/meetings" element={<PrivateRoute><MeetingsPage /></PrivateRoute>} />
          <Route path="/outbound" element={<PrivateRoute><OutboundPage /></PrivateRoute>} />
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
