import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import AppLayout from '@/components/layout/AppLayout'
import Landing from '@/pages/Landing'
import Login from '@/pages/auth/Login'
import Register from '@/pages/auth/Register'
import Dashboard from '@/pages/Dashboard'
import MarketPrices from '@/pages/MarketPrices'
import PriceForecast from '@/pages/PriceForecast'
import FindBuyers from '@/pages/FindBuyers'
import MyListings from '@/pages/MyListings'
import StorageAdvisor from '@/pages/StorageAdvisor'
import QualityCheck from '@/pages/QualityCheck'
import IncomeAnalytics from '@/pages/IncomeAnalytics'
import AIAssistant from '@/pages/AIAssistant'
import Notifications from '@/pages/Notifications'
import Profile from '@/pages/Profile'
import AdminDashboard from '@/pages/admin/AdminDashboard'

function ProtectedRoute({ children, roles }) {
  const { isAuthenticated, role } = useAuthStore()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  if (roles && !roles.includes(role)) return <Navigate to="/dashboard" replace />
  return children
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public */}
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected */}
        <Route path="/" element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
          <Route path="dashboard"        element={<Dashboard />} />
          <Route path="market-prices"    element={<MarketPrices />} />
          <Route path="price-forecast"   element={<PriceForecast />} />
          <Route path="find-buyers"      element={<FindBuyers />} />
          <Route path="my-listings"      element={<MyListings />} />
          <Route path="storage-advisor"  element={<StorageAdvisor />} />
          <Route path="quality-check"    element={<QualityCheck />} />
          <Route path="income-analytics" element={<IncomeAnalytics />} />
          <Route path="ai-assistant"     element={<AIAssistant />} />
          <Route path="notifications"    element={<Notifications />} />
          <Route path="profile"          element={<Profile />} />
          <Route path="admin" element={
            <ProtectedRoute roles={['ADMIN']}><AdminDashboard /></ProtectedRoute>
          } />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
