import { useQuery } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { TrendingUp, TrendingDown, Minus, AlertTriangle, Sprout } from 'lucide-react'
import { farmerService, priceService } from '@/services/services'
import { useAuthStore } from '@/store/authStore'
import { Link } from 'react-router-dom'

function PriceCard({ crop, price, trend, isDemo }) {
  const { t } = useTranslation()
  const TIcon = trend === 'UP' ? TrendingUp : trend === 'DOWN' ? TrendingDown : Minus
  const color  = trend === 'UP' ? 'text-green-600' : trend === 'DOWN' ? 'text-red-500' : 'text-gray-400'
  return (
    <div className="card">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-semibold text-gray-500">{crop}</span>
        {isDemo && <span className="badge-yellow text-[10px]">DEMO</span>}
      </div>
      <p className="text-2xl font-bold text-gray-900">
        ₹{price?.toLocaleString('en-IN') || '—'}
      </p>
      <p className="text-xs text-gray-400">{t('dashboard.per_quintal')}</p>
      <div className={`flex items-center gap-1 mt-2 ${color}`}>
        <TIcon size={14} />
        <span className="text-xs font-medium">{trend || 'STABLE'}</span>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const { t } = useTranslation()
  const { user } = useAuthStore()

  const { data: dashboard } = useQuery({
    queryKey: ['farmer-dashboard'],
    queryFn: farmerService.getDashboard,
  })

  const { data: cottonPrices } = useQuery({
    queryKey: ['prices-cotton'],
    queryFn: () => priceService.getCurrent({ crop: 'Cotton' }),
  })

  const { data: groundnutPrices } = useQuery({
    queryKey: ['prices-groundnut'],
    queryFn: () => priceService.getCurrent({ crop: 'Groundnut' }),
  })

  const bestCotton    = cottonPrices?.[0]
  const bestGroundnut = groundnutPrices?.[0]
  const isDemo = dashboard?.demo_mode ?? true

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-900">
            {t('dashboard.welcome')} 🌾
          </h1>
          <p className="text-sm text-gray-400">Gujarat Cotton & Groundnut Platform</p>
        </div>
        {isDemo && (
          <div className="demo-banner flex items-center gap-1.5">
            <AlertTriangle size={12} />
            {t('dashboard.demo_notice')}
          </div>
        )}
      </div>

      {/* Market Snapshot */}
      <div>
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
          {t('dashboard.market_snapshot')}
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <PriceCard
            crop={t('dashboard.cotton')}
            price={bestCotton?.modal_price}
            trend="UP"
            isDemo={bestCotton?.is_demo}
          />
          <PriceCard
            crop={t('dashboard.groundnut')}
            price={bestGroundnut?.modal_price}
            trend="STABLE"
            isDemo={bestGroundnut?.is_demo}
          />
          <div className="card">
            <p className="text-sm font-semibold text-gray-500 mb-1">Active Listings</p>
            <p className="text-2xl font-bold text-gray-900">2</p>
            <Link to="/my-listings" className="text-xs text-green-600 mt-2 inline-block">View all →</Link>
          </div>
          <div className="card">
            <p className="text-sm font-semibold text-gray-500 mb-1">Buyer Matches</p>
            <p className="text-2xl font-bold text-gray-900">3</p>
            <Link to="/find-buyers" className="text-xs text-green-600 mt-2 inline-block">View buyers →</Link>
          </div>
        </div>
      </div>

      {/* Quick actions */}
      <div>
        <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">Quick Actions</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {[
            { label: 'Check Prices', to: '/market-prices', color: 'bg-green-50 text-green-700 border-green-100' },
            { label: 'Get AI Advice', to: '/storage-advisor', color: 'bg-blue-50 text-blue-700 border-blue-100' },
            { label: 'Find Buyers', to: '/find-buyers', color: 'bg-amber-50 text-amber-700 border-amber-100' },
            { label: 'Ask AI', to: '/ai-assistant', color: 'bg-purple-50 text-purple-700 border-purple-100' },
          ].map(({ label, to, color }) => (
            <Link key={to} to={to} className={`card border ${color} text-center py-4 font-semibold text-sm hover:opacity-80 transition-opacity`}>
              {label}
            </Link>
          ))}
        </div>
      </div>

      {/* AI Insight */}
      <div className="card border-l-4 border-green-500">
        <div className="flex items-start gap-3">
          <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center shrink-0">
            <Sprout size={16} className="text-green-700" />
          </div>
          <div>
            <p className="font-semibold text-sm text-gray-900 mb-1">{t('dashboard.ai_insight')}</p>
            <p className="text-sm text-gray-600">
              Cotton prices are trending upward this week at Rajkot mandi.
              Based on historical patterns, consider comparing prices at Gondal and Morbi mandis before selling.
            </p>
            <p className="text-xs text-gray-400 mt-2">AI-generated insight — advisory only.</p>
          </div>
        </div>
      </div>
    </div>
  )
}
