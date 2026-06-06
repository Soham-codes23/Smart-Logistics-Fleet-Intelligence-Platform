import { useEffect, useState, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';

// Fix Leaflet's default icon path issues
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

export default function LiveMap() {
  const [vehicleLocations, setVehicleLocations] = useState({});
  const ws = useRef(null);

  useEffect(() => {
    // Connect to admin websocket
    ws.current = new WebSocket('ws://localhost:8000/ws/admin');
    
    ws.current.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === 'location_update') {
        setVehicleLocations(prev => ({
          ...prev,
          [message.vehicle_id]: message.data
        }));
      }
    };

    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, []);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden h-[600px] flex flex-col">
      <div className="px-6 py-4 border-b border-slate-200 bg-slate-50 flex justify-between items-center">
        <h2 className="text-lg font-medium text-slate-800">Live Fleet Tracking</h2>
        <span className="flex items-center text-sm text-slate-500">
          <span className="w-2 h-2 rounded-full bg-green-500 mr-2 animate-pulse"></span>
          Live Updates Active
        </span>
      </div>
      <div className="flex-1 relative z-0">
        <MapContainer 
          center={[39.8283, -98.5795]} 
          zoom={4} 
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
          />
          {Object.entries(vehicleLocations).map(([id, loc]) => (
            <Marker key={id} position={[loc.lat, loc.lng]}>
              <Popup>
                Vehicle ID: {id.substring(0,8)}...<br/>
                Lat: {loc.lat.toFixed(4)}<br/>
                Lng: {loc.lng.toFixed(4)}
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
    </div>
  );
}
