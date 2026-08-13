import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { AlertTriangle, CheckCircle, XCircle, Minus } from 'lucide-react'
import toast from 'react-hot-toast'
import { storageService } from '@/services/services'

const CROP_OPTIONS = [{ id: 1, name: 'Cotton' }, { id: 2, name: 'Groundnut' }]
const MANDIS = [
  { id: 1, name: 'Rajkot' }, { id: 2, name: 'Gondal' }, { id: 3, name: 'Morbi' },
  { id: 4, name: 'Amreli' }, { id: 5, name: 'Bhavnagar' },
]

const REC_STYLES = {
  SELL:  { bg: 'border-green-500 bg-green-50',  icon: CheckCircle, color: 'text-green-700', label: 'SELL NOW' },
  WAIT:  { bg: 'border-blue-500 bg-blue-50',    icon: Minus,       color: 'text-blue-700',  label: 'WAIT' },
  STORE: { bg: 'border-amber-500 bg-amber-50',  icon: Minus,       color: 'text-amber-700', label: 'STORE' },
}

export default function StorageAdvisor() {
  const [form, setForm] = useState({
    crop_id: 1, mandi_id: 1, quantity_qtl: 50, urgency: 'MEDIUM',
    risk_tolerance: 'MEDIUM', days_can_store: 90, cost_per_day_per_qtl: 0.5,
  })

  const { mutate, data: advice, isPending } = useMutation({
    mutationFn: storageService.getAdvice,
    onError: (err) => toast.error(err.response?.data?.detail || 'Failed to get advice.'),
  })

  const rec = advice ? (REC_STYLES[advice.recommendation] || REC_STYLES.SELL) : null

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div>
        <h1 className="text-xl font-bold text-gray-900">Storage & Selling Advisor</h1>
        <p className="text-sm text-gray-400">AI helps you decide: Sell Now, Wait, or Store</p>
      </div>

      <div className="demo-banner flex items-center gap-2">
        <AlertTriangle size={12} />
        AI recommendation is advisory. Final selling decision remains with the farmer.
      </div>

      {/* Form */}
      <div className="card space-y-4">
        <h2 className="font-semibold text-gray-700">Your Crop Details</h2>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Crop</label>
            <select
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.crop_id}
              onChange={e => setForm({ ...form, crop_id: Number(e.target.value) })}
            >
              {CROP_OPTIONS.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Mandi</label>
            <select
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.mandi_id}
              onChange={e => setForm({ ...form, mandi_id: Number(e.target.value) })}
            >
              {MANDIS.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Quantity (quintals)</label>
            <input type="number" min="1"
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.quantity_qtl}
              onChange={e => setForm({ ...form, quantity_qtl: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Days can store</label>
            <input type="number" min="0" max="365"
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.days_can_store}
              onChange={e => setForm({ ...form, days_can_store: Number(e.target.value) })}
            />
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Urgency</label>
            <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.urgency} onChange={e => setForm({ ...form, urgency: e.target.value })}>
              {['LOW','MEDIUM','HIGH'].map(v => <option key={v} value={v}>{v}</option>)}
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Risk Tolerance</label>
            <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm"
              value={form.risk_tolerance} onChange={e => setForm({ ...form, risk_tolerance: e.target.value })}>
              {['LOW','MEDIUM','HIGH'].map(v => <option key={v} value={v}>{v}</option>)}
            </select>
          </div>
        </div>
        <button onClick={() => mutate(form)} disabled={isPending} className="btn-primary">
          {isPending ? 'Analyzing...' : 'Get AI Recommendation'}
        </button>
      </div>

      {/* Result */}
      {advice && rec && (
        <div className={`card border-l-4 ${rec.bg}`}>
          <div className="flex items-center gap-3 mb-4">
            <rec.icon size={24} className={rec.color} />
            <div>
              <p className="text-xs text-gray-500 font-medium">AI Recommendation</p>
              <p className={`text-2xl font-extrabold ${rec.color}`}>{rec.label}</p>
            </div>
            <div className="ml-auto text-center">
              <p className="text-xs text-gray-400">Confidence</p>
              <p className="text-xl font-bold text-gray-700">{Math.round(advice.confidence * 100)}%</p>
            </div>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
            {[
              { label: 'Current Price', value: `₹${advice.current_price?.toLocaleString('en-IN')}` },
              { label: 'Forecast Low',  value: `₹${advice.forecast_price_low?.toLocaleString('en-IN')}` },
              { label: 'Forecast High', value: `₹${advice.forecast_price_high?.toLocaleString('en-IN')}` },
              { label: 'Est. Storage Cost', value: `₹${advice.estimated_storage_cost?.toLocaleString('en-IN')}` },
            ].map(({ label, value }) => (
              <div key={label} className="bg-white rounded-lg p-3 border border-gray-100">
                <p className="text-xs text-gray-400">{label}</p>
                <p className="font-bold text-gray-800">{value}</p>
              </div>
            ))}
          </div>
          <div className="mb-3">
            <p className="text-sm font-semibold text-gray-700 mb-1">Reasoning:</p>
            {advice.reasoning?.map((r, i) => <p key={i} className="text-sm text-gray-600">• {r}</p>)}
          </div>
          <div className="mb-3">
            <p className="text-sm font-semibold text-gray-700 mb-1">Risks:</p>
            {advice.risks?.map((r, i) => <p key={i} className="text-sm text-red-600">⚠️ {r}</p>)}
          </div>
          <p className="text-xs text-gray-400 italic">{advice.disclaimer}</p>
        </div>
      )}
    </div>
  )
}
