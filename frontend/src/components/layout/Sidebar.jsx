import { NavLink, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '@/store/authStore'
import {
  LayoutDashboard, TrendingUp, BarChart3, Users, List,
  Package, Camera, DollarSign, MessageCircle, Bell,
  User, Settings, LogOut, Leaf
} from 'lucide-react'

const navItems = [
  { to: '/dashboard',        icon: LayoutDashboard, key: 'nav.dashboard' },
  { to: '/market-prices',    icon: TrendingUp,      key: 'nav.market_prices' },
  { to: '/price-forecast',   icon: BarChart3,       key: 'nav.price_forecast' },
  { to: '/find-buyers',      icon: Users,           key: 'nav.find_buyers' },
  { to: '/my-listings',      icon: List,            key: 'nav.my_listings' },
  { to: '/storage-advisor',  icon: Package,         key: 'nav.storage_advisor' },
  { to: '/quality-check',    icon: Camera,          key: 'nav.quality_check' },
  { to: '/income-analytics', icon: DollarSign,      key: 'nav.income_analytics' },
  { to: '/ai-assistant',     icon: MessageCircle,   key: 'nav.ai_assistant' },
  { to: '/notifications',    icon: Bell,            key: 'nav.notifications' },
]

export default function Sidebar() {
  const { t } = useTranslation()
  const { logout, role } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <aside className="hidden md:flex flex-col w-60 bg-white border-r border-gray-200 shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-2 px-5 py-4 border-b border-gray-100">
        <div className="w-8 h-8 bg-green-600 rounded-lg flex items-center justify-center">
          <Leaf size={18} className="text-white" />
        </div>
        <div>
          <p className="font-bold text-sm text-gray-900">AgriConnect</p>
          <p className="text-xs text-gray-400">Cotton & Groundnut</p>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto py-3 px-2">
        {navItems.map(({ to, icon: Icon, key }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg mb-0.5 text-sm transition-colors ${
                isActive
                  ? 'bg-green-50 text-green-700 font-semibold'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`
            }
          >
            <Icon size={17} />
            {t(key)}
          </NavLink>
        ))}
        {role === 'ADMIN' && (
          <NavLink
            to="/admin"
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg mb-0.5 text-sm transition-colors ${
                isActive ? 'bg-purple-50 text-purple-700 font-semibold' : 'text-gray-600 hover:bg-gray-100'
              }`
            }
          >
            <Settings size={17} />
            {t('nav.admin')}
          </NavLink>
        )}
      </nav>

      {/* Footer */}
      <div className="p-3 border-t border-gray-100">
        <NavLink to="/profile" className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-gray-600 hover:bg-gray-100 mb-1">
          <User size={17} />
          {t('nav.profile')}
        </NavLink>
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-red-500 hover:bg-red-50 w-full"
        >
          <LogOut size={17} />
          {t('auth.logout')}
        </button>
      </div>
    </aside>
  )
}
