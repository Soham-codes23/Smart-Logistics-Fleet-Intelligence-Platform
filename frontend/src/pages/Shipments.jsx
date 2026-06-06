import { useState, useEffect } from 'react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function Shipments() {
  const [shipments, setShipments] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    const fetchShipments = async () => {
      try {
        const res = await api.get('/shipments');
        setShipments(res.data);
      } catch (err) {
        console.error('Error fetching shipments', err);
      } finally {
        setLoading(false);
      }
    };
    fetchShipments();
  }, []);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="px-6 py-5 border-b border-slate-200 flex justify-between items-center bg-slate-50/50">
        <h2 className="text-lg font-medium text-slate-800">Deliveries & Shipments</h2>
        {user?.role === 'ADMIN' && (
          <button className="bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition-colors shadow-sm shadow-brand-500/20">
            Create Shipment
          </button>
        )}
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-slate-500 uppercase text-xs tracking-wider border-b border-slate-200">
            <tr>
              <th className="px-6 py-4 font-semibold">Tracking No.</th>
              <th className="px-6 py-4 font-semibold">Origin</th>
              <th className="px-6 py-4 font-semibold">Destination</th>
              <th className="px-6 py-4 font-semibold">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr>
                <td colSpan="4" className="px-6 py-8 text-center text-slate-400">Loading shipments...</td>
              </tr>
            ) : shipments.length === 0 ? (
              <tr>
                <td colSpan="4" className="px-6 py-8 text-center text-slate-400">No shipments found.</td>
              </tr>
            ) : (
              shipments.map(shipment => (
                <tr key={shipment.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="px-6 py-4 font-medium text-slate-800">{shipment.tracking_number}</td>
                  <td className="px-6 py-4 text-slate-600 truncate max-w-[200px]">{shipment.origin_address}</td>
                  <td className="px-6 py-4 text-slate-600 truncate max-w-[200px]">{shipment.destination_address}</td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium capitalize ${
                      shipment.status === 'DELIVERED' ? 'bg-green-100 text-green-800' :
                      shipment.status === 'IN_TRANSIT' ? 'bg-blue-100 text-blue-800' :
                      shipment.status === 'FAILED' ? 'bg-red-100 text-red-800' :
                      'bg-slate-100 text-slate-800'
                    }`}>
                      {shipment.status.toLowerCase().replace('_', ' ')}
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
