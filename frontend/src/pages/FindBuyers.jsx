import { useQuery } from '@tanstack/react-query'
import { listingService, matchingService } from '@/services/services'
import { Star, CheckCircle, MapPin } from 'lucide-react'
import { useState } from 'react'

export default function FindBuyers() {
  const [selectedListing, setSelectedListing] = useState(null)

  const { data: listings = [] } = useQuery({
    queryKey: ['listings-active'],
    queryFn: () => listingService.browse({ status: 'ACTIVE' }),
  })

  const { data: matches, isLoading: matchLoading } = useQuery({
    queryKey: ['matches', selectedListing],
    queryFn: () => matchingService.getMatches(selectedListing),
    enabled: !!selectedListing,
  })

  const buyers = matches?.matches || []

  return (
    <div className="max-w-4xl mx-auto space-y-5">
      <div>
        <h1 className="text-xl font-bold text-gray-900">Find Buyers</h1>
        <p className="text-sm text-gray-400">AI-matched buyers for your crop listings</p>
      </div>

      {/* Select listing */}
      {listings.length > 0 && (
        <div>
          <label className="text-sm font-medium text-gray-600 mb-2 block">Select a listing to find buyers:</label>
          <div className="flex flex-wrap gap-2">
            {listings.map(l => (
              <button
                key={l.id}
                onClick={() => setSelectedListing(l.id)}
                className={`px-4 py-2 rounded-lg text-sm font-medium border transition-colors ${
                  selectedListing === l.id ? 'bg-green-600 text-white border-green-600' : 'bg-white border-gray-200 text-gray-700'
                }`}
              >
                {l.crop_name} · {l.quantity_qtl} qtl · ₹{Number(l.expected_price).toLocaleString('en-IN')}
              </button>
            ))}
          </div>
        </div>
      )}

      {!selectedListing && (
        <div className="card text-center py-10 text-gray-400">
          {listings.length === 0
            ? 'Create a listing first to find matching buyers.'
            : 'Select a listing above to see AI-matched buyers.'}
        </div>
      )}

      {matchLoading && <div className="card text-center py-10 text-gray-400">Finding best matches...</div>}

      {/* Buyer cards */}
      {buyers.length > 0 && (
        <div className="space-y-3">
          <p className="text-sm font-semibold text-gray-500">
            {buyers.length} buyers found · <span className="text-gray-400 font-normal">Disclaimer: Match scores are advisory only.</span>
          </p>
          {buyers.map((b, i) => (
            <div key={b.buyer_id || i} className="card flex items-center gap-4">
              <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center shrink-0 text-blue-700 font-bold text-lg">
                {(b.buyer_org || 'B')[0]}
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <p className="font-semibold text-gray-900">{b.buyer_org}</p>
                  {b.is_verified && <CheckCircle size={14} className="text-green-600" />}
                  {b.is_demo && <span className="badge-yellow text-[10px]">DEMO</span>}
                </div>
                <div className="flex items-center gap-1 text-xs text-gray-400 mt-0.5">
                  <MapPin size={11} />
                  {b.district}
                  <span className="mx-2">·</span>
                  <Star size={11} className="text-amber-400 fill-amber-400" />
                  {b.rating}
                </div>
                <div className="flex flex-wrap gap-1 mt-1">
                  {b.reasons?.map((r, j) => (
                    <span key={j} className="text-xs text-green-600 bg-green-50 px-2 py-0.5 rounded-full">{r}</span>
                  ))}
                </div>
              </div>
              <div className="text-center shrink-0">
                <p className="text-2xl font-bold text-green-700">{b.match_pct || Math.round((b.match_score || 0) * 100)}%</p>
                <p className="text-xs text-gray-400">Match</p>
              </div>
            </div>
          ))}
          <p className="text-xs text-gray-400 text-center">AI-generated match scores are advisory only.</p>
        </div>
      )}
    </div>
  )
}
