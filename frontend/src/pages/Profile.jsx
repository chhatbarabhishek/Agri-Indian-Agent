import { useAuthStore } from '@/store/authStore'
import { useTranslation } from 'react-i18next'
import { User, Globe } from 'lucide-react'

export default function Profile() {
  const { user, role } = useAuthStore()
  const { t, i18n } = useTranslation()

  const toggleLang = () => {
    const next = i18n.language === 'en' ? 'gu' : 'en'
    i18n.changeLanguage(next)
    localStorage.setItem('agri-lang', next)
  }

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <h1 className="text-xl font-bold text-gray-900">{t('nav.profile')}</h1>

      <div className="card flex items-center gap-4">
        <div className="w-14 h-14 bg-green-100 rounded-full flex items-center justify-center">
          <User size={24} className="text-green-700" />
        </div>
        <div>
          <p className="font-semibold text-gray-900">{user?.email}</p>
          <span className={`badge-${role === 'FARMER' ? 'green' : role === 'BUYER' ? 'blue' : 'gray'} mt-1`}>{role}</span>
        </div>
      </div>

      <div className="card">
        <p className="font-semibold text-gray-700 mb-3">Language / ભાષા</p>
        <div className="flex items-center gap-3">
          <Globe size={16} className="text-gray-400" />
          <span className="text-sm text-gray-600">Current: {i18n.language === 'gu' ? 'ગુજરાતી' : 'English'}</span>
          <button onClick={toggleLang} className="btn-secondary text-sm ml-auto">
            Switch to {i18n.language === 'en' ? 'ગુજરાતી' : 'English'}
          </button>
        </div>
      </div>

      <div className="card">
        <p className="font-semibold text-gray-700 mb-2">Platform Info</p>
        <div className="space-y-1 text-sm text-gray-500">
          <p>Version: 1.0.0</p>
          <p>AI: IBM Granite (watsonx.ai)</p>
          <p>Built for Gujarat Cotton &amp; Groundnut farmers</p>
          <p className="demo-banner mt-2">⚠️ Demo Mode — data is simulated.</p>
        </div>
      </div>
    </div>
  )
}
