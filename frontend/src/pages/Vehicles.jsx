import { useState, useEffect } from 'react';
import api from '../services/api';

export default function Vehicles() {
  const [vehicles, setVehicles] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchVehicles = async () => {
      try {
        const res = await api.get('/vehicles');
        setVehicles(res.data);
      } catch (err) {
        console.error('Error fetching vehicles', err);
      } finally {
        setLoading(false);
      }
    };
    fetchVehicles();
  }, []);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="px-6 py-5 border-b border-slate-200 flex justify-between items-center bg-slate-50/50">
        <h2 className="text-lg font-medium text-slate-800">Fleet Vehicles</h2>
        <button className="bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition-colors shadow-sm shadow-brand-500/20">
          Add Vehicle
        </button>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-slate-500 uppercase text-xs tracking-wider border-b border-slate-200">
            <tr>
              <th className="px-6 py-4 font-semibold">License Plate</th>
              <th className="px-6 py-4 font-semibold">Make/Model</th>
              <th className="px-6 py-4 font-semibold">Capacity</th>
              <th className="px-6 py-4 font-semibold">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr>
                <td colSpan="4" className="px-6 py-8 text-center text-slate-400">Loading vehicles...</td>
              </tr>
            ) : vehicles.length === 0 ? (
              <tr>
                <td colSpan="4" className="px-6 py-8 text-center text-slate-400">No vehicles found.</td>
              </tr>
            ) : (
              vehicles.map(vehicle => (
                <tr key={vehicle.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="px-6 py-4 font-medium text-slate-800">{vehicle.license_plate}</td>
                  <td className="px-6 py-4 text-slate-600">{vehicle.make} {vehicle.model}</td>
                  <td className="px-6 py-4 text-slate-600">{vehicle.capacity_kg} kg</td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium capitalize ${
                      vehicle.status === 'AVAILABLE' ? 'bg-green-100 text-green-800' :
                      vehicle.status === 'ON_ROUTE' ? 'bg-blue-100 text-blue-800' :
                      'bg-orange-100 text-orange-800'
                    }`}>
                      {vehicle.status.toLowerCase().replace('_', ' ')}
                    </span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
