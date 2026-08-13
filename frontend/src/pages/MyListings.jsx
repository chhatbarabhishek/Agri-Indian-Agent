import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2, AlertTriangle } from 'lucide-react'
import toast from 'react-hot-toast'
import { listingService } from '@/services/services'

const CROPS = [{ id: 1, name: 'Cotton' }, { id: 2, name: 'Groundnut' }]
const STATUS_COLORS = {
  ACTIVE: 'badge-green', SOLD: 'badge-blue', WITHDRAWN: 'badge-red', EXPIRED: 'badge-gray'
}

export default function MyListings() {
  const queryClient = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({
    crop_id: 1, quantity_qtl: 50, quality_grade: 'UNGRADED',
    expected_price: 7200, district: 'Rajkot', description: ''
  })

  const { data: listings = [], isLoading } = useQuery({
    queryKey: ['my-listings'],
    queryFn: () => listingService.browse({ status: 'ACTIVE' }),
  })

  const createMut = useMutation({
    mutationFn: listingService.create,
    onSuccess: () => {
      toast.success('Listing created!')
      queryClient.invalidateQueries(['my-listings'])
      setShowForm(false)
    },
    onError: (e) => toast.error(e.response?.data?.detail || 'Failed to create listing.'),
  })

  const deleteMut = useMutation({
    mutationFn: listingService.remove,
    onSuccess: () => {
      toast.success('Listing withdrawn.')
      queryClient.invalidateQueries(['my-listings'])
    },
  })

  const f = (key) => ({
    value: form[key],
    onChange: (e) => setForm({ ...form, [key]: e.target.value }),
  })

  return (
    <div className="max-w-4xl mx-auto space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-900">My Crop Listings</h1>
          <p className="text-sm text-gray-400">Manage your crop listings for buyers</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary flex items-center gap-2">
          <Plus size={16} /> New Listing
        </button>
      </div>

      {/* Create form */}
      {showForm && (
        <div className="card space-y-4">
          <h2 className="font-semibold text-gray-700">Create New Listing</h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium text-gray-600 mb-1 block">Crop</label>
              <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('crop_id')}>
                {CROPS.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-600 mb-1 block">Quantity (qtl)</label>
              <input type="number" min="1" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('quantity_qtl')} />
            </div>
            <div>
              <label className="text-sm font-medium text-gray-600 mb-1 block">Expected Price (₹/qtl)</label>
              <input type="number" min="1" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('expected_price')} />
            </div>
            <div>
              <label className="text-sm font-medium text-gray-600 mb-1 block">Quality Grade</label>
              <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('quality_grade')}>
                {['UNGRADED','A','B','C'].map(g => <option key={g} value={g}>{g}</option>)}
              </select>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-600 mb-1 block">District</label>
              <input type="text" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('district')} />
            </div>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 mb-1 block">Description</label>
            <textarea rows={2} className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" {...f('description')} />
          </div>
          <div className="flex gap-3">
            <button onClick={() => createMut.mutate({...form, crop_id: Number(form.crop_id), quantity_qtl: Number(form.quantity_qtl), expected_price: Number(form.expected_price)})} className="btn-primary" disabled={createMut.isPending}>
              {createMut.isPending ? 'Creating...' : 'Create Listing'}
            </button>
            <button onClick={() => setShowForm(false)} className="btn-secondary">Cancel</button>
          </div>
        </div>
      )}

      {/* Listings table */}
      {isLoading ? (
        <div className="card text-center py-10 text-gray-400">Loading...</div>
      ) : listings.length === 0 ? (
        <div className="card text-center py-10">
          <p className="text-gray-400">No active listings. Click <strong>New Listing</strong> to get started.</p>
        </div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                {['Crop','Qty (qtl)','Expected Price','Grade','District','Status',''].map(h => (
                  <th key={h} className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {listings.map(l => (
                <tr key={l.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{l.crop_name}</td>
                  <td className="px-4 py-3">{l.quantity_qtl}</td>
                  <td className="px-4 py-3 font-semibold text-green-700">₹{Number(l.expected_price).toLocaleString('en-IN')}</td>
                  <td className="px-4 py-3"><span className="badge-gray">{l.quality_grade}</span></td>
                  <td className="px-4 py-3 text-gray-500">{l.district}</td>
                  <td className="px-4 py-3"><span className={STATUS_COLORS[l.status] || 'badge-gray'}>{l.status}</span></td>
                  <td className="px-4 py-3">
                    <button onClick={() => deleteMut.mutate(l.id)} className="text-red-400 hover:text-red-600">
                      <Trash2 size={15} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
