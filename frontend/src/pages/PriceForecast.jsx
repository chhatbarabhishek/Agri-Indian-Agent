import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { AlertTriangle, TrendingUp } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, ReferenceLine } from 'recharts'
import { priceService } from '@/services/services'

const MANDIS = [
  { id: 1, name: 'Rajkot' }, { id: 2, name: 'Gondal' }, { id: 3, name: 'Morbi' },
  { id: 4, name: 'Amreli' }, { id: 5, name: 'Bhavnagar' },
]

export default function PriceForecast() {
  const [crop, setCrop] = useState('Cotton')
  const [mandiId, setMandiId] = useState(1)

  const { data: history } = useQuery({
    queryKey: ['history', crop, mandiId],
    queryFn: () => priceService.getHistory({ crop, mandi_id: mandiId, days: 60 }),
  })

  const { data: forecast } = useQuery({
    queryKey: ['forecast', crop, mandiId],
    queryFn: () => priceService.getForecast({ crop, mandi_id: mandiId, horizon_days: 14 }),
  })

  // Build chart data: historical + forecast zone
  const chartData = history?.data?.slice(-30).map(h => ({
    date: h.date.slice(5), // MM-DD
    price: h.modal_price,
    type: 'actual',
  })) || []

  if (forecast) {
    chartData.push({
      date: '→ Forecast',
      low: forecast.forecast_price_low,
      high: forecast.forecast_price_high,
      price: (forecast.forecast_price_low + forecast.forecast_price_high) / 2,
      type: 'forecast',
    })
  }

  const confPct = forecast ? Math.round(forecast.confidence * 100) : null

  return (
    <div className="max-w-4xl mx-auto space-y-5">
      <div>
        <h1 className="text-xl font-bold text-gray-900">AI Price Forecast</h1>
        <p className="text-sm text-gray-400">14-day price outlook powered by AI baseline model</p>
      </div>

      <div className="demo-banner flex items-center gap-2">
        <AlertTriangle size={12} />
        AI price forecast — not a guaranteed market outcome. Historical data is simulated (demo mode).
      </div>

      {/* Controls */}
      <div className="flex flex-wrap gap-3">
        <div className="flex gap-2">
          {['Cotton', 'Groundnut'].map(c => (
            <button key={c} onClick={() => setCrop(c)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium border ${crop === c ? 'bg-green-600 text-white border-green-600' : 'bg-white border-gray-200'}`}>
              {c}
            </button>
          ))}
        </div>
        <select
          value={mandiId}
          onChange={e => setMandiId(Number(e.target.value))}
          className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
        >
          {MANDIS.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}
        </select>
      </div>

      {/* Forecast card */}
      {forecast && (
        <div className="card border-l-4 border-blue-500">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-sm font-semibold text-gray-500 mb-1">14-Day Forecast for {crop}</p>
              <p className="text-2xl font-bold text-blue-700">
                ₹{forecast.forecast_price_low?.toLocaleString('en-IN')} – ₹{forecast.forecast_price_high?.toLocaleString('en-IN')}
              </p>
              <p className="text-xs text-gray-400 mt-0.5">per quintal</p>
            </div>
            <div className="text-center">
              <p className="text-xs text-gray-400 mb-1">Confidence</p>
              <p className="text-xl font-bold text-blue-600">{confPct}%</p>
            </div>
          </div>
          <div className="mt-3 space-y-1">
            {Object.values(forecast.factors || {}).map((f, i) => (
              <p key={i} className="text-xs text-gray-500">• {f}</p>
            ))}
          </div>
        </div>
      )}

      {/* Chart */}
      <div className="card">
        <p className="text-sm font-semibold text-gray-700 mb-4">Price History (30 days) + Forecast</p>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="date" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} domain={['auto', 'auto']} />
            <Tooltip formatter={(v) => `₹${v?.toLocaleString('en-IN')}`} />
            <Line type="monotone" dataKey="price" stroke="#16a34a" strokeWidth={2} dot={false} name="Price" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <p className="text-xs text-gray-400 text-center">
        Model: {forecast?.model_used} · AI forecast only — not a guaranteed market outcome.
      </p>
    </div>
  )
}
