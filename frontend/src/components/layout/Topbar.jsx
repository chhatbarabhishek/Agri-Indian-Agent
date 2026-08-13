import { Bell } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'

export default function Topbar() {
  const { t, i18n } = useTranslation()
  const { user, role } = useAuthStore()

  const toggleLang = () => {
    const next = i18n.language === 'en' ? 'gu' : 'en'
    i18n.changeLanguage(next)
    localStorage.setItem('agri-lang', next)
  }

  return (
    <header className="bg-white border-b border-gray-200 px-4 md:px-6 py-3 flex items-center justify-between shrink-0">
      <div className="text-sm text-gray-500 md:hidden font-semibold text-green-700">AgriConnect</div>
      <div className="hidden md:block" />

      <div className="flex items-center gap-3">
        {/* Language toggle */}
        <button
          onClick={toggleLang}
          className="text-xs font-semibold px-3 py-1.5 rounded-full border border-gray-200 text-gray-600 hover:bg-gray-100 transition-colors"
        >
          {i18n.language === 'en' ? 'GU' : 'EN'}
        </button>

        {/* Notifications */}
        <Link to="/notifications" className="relative p-2 rounded-lg hover:bg-gray-100 text-gray-500">
          <Bell size={18} />
        </Link>

        {/* Role badge */}
        <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${
          role === 'FARMER' ? 'bg-green-100 text-green-700' :
          role === 'BUYER'  ? 'bg-blue-100 text-blue-700' :
          'bg-purple-100 text-purple-700'
        }`}>
          {role}
        </span>
      </div>
    </header>
  )
}
