import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../hooks/useAuth';
import { Truck, LogOut, Navigation } from 'lucide-react';
import api from '../services/api';

export default function DriverApp() {
  const { user, logout } = useAuth();
  const [isSharing, setIsSharing] = useState(false);
  const [location, setLocation] = useState(null);
  const [assignedVehicle, setAssignedVehicle] = useState(null);
  const ws = useRef(null);
  const watchId = useRef(null);

  useEffect(() => {
    // Fetch assigned vehicle (dummy implementation for now - assume driver finds their vehicle)
    // In a real app, backend returns the vehicle assigned to this driver ID
  }, []);

  const startSharing = () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser");
      return;
    }
    
    // Hardcoded vehicle ID for demo purposes - in real app, get from assignedVehicle
    const vehicleId = "550e8400-e29b-41d4-a716-446655440000"; 
    
    ws.current = new WebSocket(`ws://localhost:8000/ws/tracking/${vehicleId}`);
    
    ws.current.onopen = () => {
      setIsSharing(true);
      watchId.current = navigator.geolocation.watchPosition(
        (pos) => {
          const newLoc = { lat: pos.coords.latitude, lng: pos.coords.longitude };
          setLocation(newLoc);
          ws.current.send(JSON.stringify(newLoc));
        },
        (err) => console.error(err),
        { enableHighAccuracy: true }
      );
    };
  };

  const stopSharing = () => {
    if (watchId.current) {
      navigator.geolocation.clearWatch(watchId.current);
    }
    if (ws.current) {
      ws.current.close();
    }
    setIsSharing(false);
  };

  return (
    <div className="min-h-screen bg-slate-100 flex flex-col">
      <header className="bg-slate-900 text-white p-4 flex justify-between items-center shadow-md">
        <div className="flex items-center">
          <Truck className="w-6 h-6 text-brand-400 mr-2" />
          <h1 className="text-lg font-semibold">Driver Portal</h1>
        </div>
        <button onClick={logout} className="p-2 text-slate-400 hover:text-white transition-colors">
          <LogOut className="w-5 h-5" />
        </button>
      </header>
      
      <main className="flex-1 p-4 flex flex-col items-center justify-center">
        <div className="bg-white rounded-2xl shadow-xl border border-slate-200 p-8 max-w-sm w-full text-center">
          <h2 className="text-2xl font-bold text-slate-800 mb-2">Welcome, {user?.full_name}</h2>
          <p className="text-slate-500 mb-8">Share your live location with dispatch</p>
          
          <div className="mb-8">
            <div className={`w-32 h-32 mx-auto rounded-full flex items-center justify-center transition-all ${
              isSharing ? 'bg-green-100 shadow-[0_0_40px_rgba(34,197,94,0.4)]' : 'bg-slate-100'
            }`}>
              <Navigation className={`w-12 h-12 ${isSharing ? 'text-green-500 animate-bounce' : 'text-slate-400'}`} />
            </div>
          </div>
          
          {location && isSharing && (
            <div className="text-sm text-slate-500 mb-6 bg-slate-50 py-2 rounded-lg">
              Lat: {location.lat.toFixed(4)} • Lng: {location.lng.toFixed(4)}
            </div>
          )}
          
          <button
            onClick={isSharing ? stopSharing : startSharing}
            className={`w-full py-4 rounded-xl font-bold text-lg shadow-sm transition-all active:scale-95 ${
              isSharing 
                ? 'bg-red-50 text-red-600 border-2 border-red-200 hover:bg-red-100' 
                : 'bg-brand-600 text-white shadow-brand-500/30 hover:bg-brand-700 hover:shadow-lg'
            }`}
          >
            {isSharing ? 'Stop Sharing' : 'Start Location Sharing'}
          </button>
        </div>
      </main>
    </div>
  );
}
