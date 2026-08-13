import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertTriangle, RefreshCw, TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { priceService } from '@/services/services'

const CROPS = ['Cotton', 'Groundnut']
const DISTRICTS = ['All', 'Rajkot', 'Morbi', 'Amreli', 'Bhavnagar', 'Junagadh', 'Jamnagar', 'Surendranagar', 'Botad']

function TrendIcon({ trend }) {
  if (trend === 'UP') return <TrendingUp size={14} className="text-green-600" />
  if (trend === 'DOWN') return <TrendingDown size={14} className="text-red-500" />
  return <Minus size={14} className="text-gray-400" />
}

export default function MarketPrices() {
  const { t } = useTranslation()
  const [crop, setCrop] = useState('Cotton')
  const [district, setDistrict] = useState('All')

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['prices', crop, district],
    queryFn: () => priceService.getCurrent({
      crop,
      ...(district !== 'All' ? { district } : {}),
    }),
  })

  const prices = data || []
  const isDemo = prices[0]?.is_demo

  return (
    <div className="max-w-5xl mx-auto space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-900">{t('prices.title')}</h1>
          <p className="text-sm text-gray-400">Live Gujarat mandi prices</p>
        </div>
        <button onClick={() => refetch()} className="btn-secondary flex items-center gap-2 text-sm">
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {isDemo && (
        <div className="demo-banner flex items-center gap-2">
          <AlertTriangle size={12} />
          <span>{t('prices.demo_label')} — Market data shown is simulated for demonstration purposes.</span>
        </div>
      )}

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div>
          <label className="text-xs font-medium text-gray-500 block mb-1">{t('prices.filter_crop')}</label>
          <div className="flex gap-2">
            {CROPS.map(c => (
              <button key={c} onClick={() => setCrop(c)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors ${
                  crop === c ? 'bg-green-600 text-white border-green-600' : 'bg-white border-gray-200 text-gray-700 hover:bg-gray-50'
                }`}>{c}</button>
            ))}
          </div>
        </div>
        <div>
          <label className="text-xs font-medium text-gray-500 block mb-1">{t('prices.filter_district')}</label>
          <select
            value={district}
            onChange={e => setDistrict(e.target.value)}
            className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
          >
            {DISTRICTS.map(d => <option key={d} value={d}>{d}</option>)}
          </select>
        </div>
      </div>

      {/* Table */}
      {isLoading ? (
        <div className="card text-center text-gray-400 py-10">{t('common.loading')}</div>
      ) : prices.length === 0 ? (
        <div className="card text-center text-gray-400 py-10">{t('common.no_data')}</div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  {[t('prices.mandi'), 'District', t('prices.min'), t('prices.max'), t('prices.modal'), 'Variety', ''].map(h => (
                    <th key={h} className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {prices.map((p, i) => (
                  <tr key={i} className="hover:bg-gray-50">
                    <td className="px-4 py-3 font-medium text-gray-900">{p.mandi_name}</td>
                    <td className="px-4 py-3 text-gray-500">{p.district}</td>
                    <td className="px-4 py-3 text-gray-700">₹{p.min_price?.toLocaleString('en-IN')}</td>
                    <td className="px-4 py-3 text-gray-700">₹{p.max_price?.toLocaleString('en-IN')}</td>
                    <td className="px-4 py-3 font-bold text-green-700">₹{p.modal_price?.toLocaleString('en-IN')}</td>
                    <td className="px-4 py-3 text-gray-400">{p.variety}</td>
                    <td className="px-4 py-3"><TrendIcon trend={p.trend} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
