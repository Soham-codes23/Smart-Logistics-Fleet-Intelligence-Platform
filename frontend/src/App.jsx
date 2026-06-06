import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import AdminLayout from './layouts/AdminLayout';
import Dashboard from './pages/Dashboard';
import Vehicles from './pages/Vehicles';
import Shipments from './pages/Shipments';
import LiveMap from './pages/LiveMap';
import DriverApp from './pages/DriverApp';

function App() {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route path="/driver" element={
            <ProtectedRoute>
              <DriverApp />
            </ProtectedRoute>
          } />

          {/* Protected Routes */}
          <Route
            path="/"
            element={
              <ProtectedRoute requireAdmin={true}>
                <AdminLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Dashboard />} />
            <Route path="vehicles" element={<Vehicles />} />
            <Route path="shipments" element={<Shipments />} />
            <Route path="map" element={<LiveMap />} />
          </Route>
        </Routes>
      </AuthProvider>
    </Router>
  );
}

export default App;
