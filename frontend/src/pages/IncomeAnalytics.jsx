import { useQuery } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { incomeService } from '@/services/services'
import { Sprout, TrendingUp } from 'lucide-react'

const PIE_COLORS = ['#16a34a', '#ca8a04', '#0284c7', '#7c5cd8']

export default function IncomeAnalytics() {
  const { data, isLoading } = useQuery({
    queryKey: ['income-summary'],
    queryFn: incomeService.getSummary,
  })

  if (isLoading) return <div className="card text-center py-16 text-gray-400">Loading analytics...</div>

  const {
    total_revenue = 0, total_expenses = 0, net_income = 0,
    total_qty_sold = 0, average_selling_price = 0,
    crop_breakdown = [], monthly_income = [],
    ai_insights = [], top_crop, period_label = 'Season',
  } = data || {}

  const kpis = [
    { label: 'Total Revenue', value: `₹${total_revenue.toLocaleString('en-IN')}`, color: 'text-green-700' },
    { label: 'Total Expenses', value: `₹${total_expenses.toLocaleString('en-IN')}`, color: 'text-red-500' },
    { label: 'Net Income', value: `₹${net_income.toLocaleString('en-IN')}`, color: net_income >= 0 ? 'text-green-700' : 'text-red-500' },
    { label: 'Qty Sold', value: `${total_qty_sold} qtl`, color: 'text-blue-700' },
    { label: 'Avg. Price', value: `₹${average_selling_price.toLocaleString('en-IN')}`, color: 'text-gray-700' },
    { label: 'Top Crop', value: top_crop || '—', color: 'text-amber-700' },
  ]

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-gray-900">Income Analytics</h1>
        <p className="text-sm text-gray-400">Your financial performance · {period_label}</p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        {kpis.map(({ label, value, color }) => (
          <div key={label} className="card">
            <p className="text-xs text-gray-400 mb-1">{label}</p>
            <p className={`text-xl font-bold ${color}`}>{value}</p>
          </div>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-5">
        {/* Monthly income bar chart */}
        <div className="card">
          <p className="text-sm font-semibold text-gray-700 mb-4">Monthly Income</p>
          {monthly_income.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={monthly_income}>
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={v => `₹${v?.toLocaleString('en-IN')}`} />
                <Bar dataKey="amount" fill="#16a34a" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex items-center justify-center text-gray-300 text-sm">No data yet</div>
          )}
        </div>

        {/* Crop pie chart */}
        <div className="card">
          <p className="text-sm font-semibold text-gray-700 mb-4">Crop Revenue Breakdown</p>
          {crop_breakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={crop_breakdown} dataKey="revenue" nameKey="crop" cx="50%" cy="50%" outerRadius={70} label={({ crop, pct }) => `${crop} ${pct}%`}>
                  {crop_breakdown.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip formatter={v => `₹${v?.toLocaleString('en-IN')}`} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex items-center justify-center text-gray-300 text-sm">No data yet</div>
          )}
        </div>
      </div>

      {/* AI Insights */}
      {ai_insights.length > 0 && (
        <div className="card border-l-4 border-green-500">
          <div className="flex items-center gap-2 mb-3">
            <Sprout size={16} className="text-green-600" />
            <p className="font-semibold text-gray-800">AI Income Insights</p>
          </div>
          {ai_insights.map((ins, i) => (
            <p key={i} className="text-sm text-gray-600 mb-1">• {ins}</p>
          ))}
          <p className="text-xs text-gray-400 mt-2">AI-generated insights — advisory only.</p>
        </div>
      )}

      {data === undefined && (
        <div className="card text-center py-10 text-gray-400">
          <TrendingUp size={32} className="mx-auto mb-2" />
          <p>No income data yet. Complete a transaction to see analytics.</p>
        </div>
      )}
    </div>
  )
}
