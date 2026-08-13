import { useQuery } from '@tanstack/react-query'
import { adminService } from '@/services/services'
import { Users, List, BarChart3, TrendingUp } from 'lucide-react'

export default function AdminDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['admin-dashboard'],
    queryFn: adminService.getDashboard,
  })

  const kpis = data ? [
    { label: 'Total Farmers',    value: data.total_farmers,      icon: Users,    color: 'text-green-700' },
    { label: 'Total Buyers',     value: data.total_buyers,       icon: Users,    color: 'text-blue-700' },
    { label: 'Active Listings',  value: data.active_listings,    icon: List,     color: 'text-amber-700' },
    { label: 'Transactions',     value: data.total_transactions, icon: BarChart3,color: 'text-purple-700' },
    { label: 'Market Value',     value: `₹${(data.total_market_value || 0).toLocaleString('en-IN')}`, icon: TrendingUp, color: 'text-green-700' },
    { label: 'Top Crop',         value: data.most_traded_crop || '—', icon: BarChart3, color: 'text-gray-700' },
    { label: 'Top Mandi',        value: data.most_active_mandi || '—', icon: BarChart3, color: 'text-gray-700' },
    { label: 'Demo Mode',        value: data.demo_mode ? 'ON' : 'OFF', icon: BarChart3, color: data.demo_mode ? 'text-amber-700' : 'text-green-700' },
  ] : []

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-sm text-gray-400">Platform-wide KPIs and management</p>
      </div>

      {isLoading ? (
        <div className="card text-center py-10 text-gray-400">Loading...</div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {kpis.map(({ label, value, icon: Icon, color }) => (
            <div key={label} className="card">
              <div className="flex items-center gap-2 mb-2">
                <Icon size={16} className={color} />
                <p className="text-xs text-gray-400 font-medium uppercase tracking-wide">{label}</p>
              </div>
              <p className={`text-2xl font-bold ${color}`}>{value}</p>
            </div>
          ))}
        </div>
      )}

      {data?.demo_mode && (
        <div className="demo-banner">⚠️ Platform is running in Demo Mode — market data is simulated.</div>
      )}
    </div>
  )
}
