import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import toast from 'react-hot-toast'
import { Leaf } from 'lucide-react'
import { authService } from '@/services/services'
import { useAuthStore } from '@/store/authStore'

const DISTRICTS = ['Rajkot','Morbi','Amreli','Bhavnagar','Junagadh','Jamnagar','Surendranagar','Botad','Porbandar','Ahmedabad','Surat','Vadodara']

export default function Register() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const login = useAuthStore((s) => s.login)
  const [form, setForm] = useState({
    email: '', password: '', full_name: '', role: 'FARMER', district: 'Rajkot', lang_pref: 'en'
  })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (form.password.length < 8) { toast.error('Password must be at least 8 characters.'); return }
    setLoading(true)
    try {
      const data = await authService.register(form)
      login(data)
      toast.success('Account created!')
      navigate('/dashboard')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed.')
    } finally {
      setLoading(false)
    }
  }

  const f = (key) => ({ value: form[key], onChange: (e) => setForm({ ...form, [key]: e.target.value }) })

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-8">
      <div className="w-full max-w-sm">
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-green-600 rounded-xl flex items-center justify-center mx-auto mb-3">
            <Leaf size={24} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">{t('auth.register_title')}</h1>
        </div>

        <form onSubmit={handleSubmit} className="card space-y-4">
          {[
            { label: t('auth.full_name'), key: 'full_name', type: 'text', placeholder: 'Your Name' },
            { label: t('auth.email'), key: 'email', type: 'email', placeholder: 'you@example.com' },
            { label: t('auth.password'), key: 'password', type: 'password', placeholder: 'Min 8 chars' },
          ].map(({ label, key, type, placeholder }) => (
            <div key={key}>
              <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
              <input
                type={type} required placeholder={placeholder}
                className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
                {...f(key)}
              />
            </div>
          ))}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('auth.role')}</label>
            <select className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm" {...f('role')}>
              <option value="FARMER">{t('auth.farmer')}</option>
              <option value="BUYER">{t('auth.buyer')}</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('auth.district')}</label>
            <select className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm" {...f('district')}>
              {DISTRICTS.map(d => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Language / ભાષા</label>
            <select className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm" {...f('lang_pref')}>
              <option value="en">English</option>
              <option value="gu">ગુજરાતી</option>
            </select>
          </div>

          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? t('common.loading') : t('auth.register')}
          </button>
        </form>

        <p className="text-center text-sm text-gray-500 mt-4">
          {t('auth.have_account')}{' '}
          <Link to="/login" className="text-green-600 font-semibold">{t('auth.login')}</Link>
        </p>
      </div>
    </div>
  )
}
