import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Bell, CheckCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { notificationService } from '@/services/services'

const TYPE_COLORS = {
  BUYER_MATCH:    'bg-green-50 border-green-100 text-green-800',
  PRICE_ALERT:    'bg-blue-50 border-blue-100 text-blue-800',
  OFFER_RECEIVED: 'bg-amber-50 border-amber-100 text-amber-800',
  OFFER_ACCEPTED: 'bg-green-50 border-green-100 text-green-800',
  OFFER_REJECTED: 'bg-red-50 border-red-100 text-red-800',
  SYSTEM:         'bg-gray-50 border-gray-100 text-gray-700',
}

export default function Notifications() {
  const qc = useQueryClient()

  const { data: notifications = [], isLoading } = useQuery({
    queryKey: ['notifications'],
    queryFn: notificationService.list,
  })

  const markAllMut = useMutation({
    mutationFn: notificationService.markAllRead,
    onSuccess: () => { toast.success('All marked as read.'); qc.invalidateQueries(['notifications']) },
  })

  const unread = notifications.filter(n => !n.is_read).length

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-900">Notifications</h1>
          {unread > 0 && <p className="text-sm text-gray-400">{unread} unread</p>}
        </div>
        {unread > 0 && (
          <button onClick={() => markAllMut.mutate()} className="btn-secondary flex items-center gap-2 text-sm">
            <CheckCheck size={14} /> Mark all read
          </button>
        )}
      </div>

      {isLoading ? (
        <div className="card text-center py-10 text-gray-400">Loading...</div>
      ) : notifications.length === 0 ? (
        <div className="card text-center py-10">
          <Bell size={32} className="mx-auto text-gray-200 mb-2" />
          <p className="text-gray-400">No notifications yet.</p>
        </div>
      ) : (
        <div className="space-y-2">
          {notifications.map(n => (
            <div key={n.id} className={`card border ${TYPE_COLORS[n.type] || 'bg-white border-gray-100'} ${!n.is_read ? 'font-medium' : 'opacity-70'}`}>
              <div className="flex items-start justify-between">
                <p className="text-sm">{n.title}</p>
                {!n.is_read && <span className="w-2 h-2 bg-green-500 rounded-full shrink-0 mt-1.5" />}
              </div>
              <p className="text-xs mt-1 opacity-70">{n.body}</p>
              <p className="text-xs opacity-40 mt-1">{new Date(n.created_at).toLocaleString()}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
