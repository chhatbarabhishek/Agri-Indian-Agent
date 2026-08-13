import { Link } from 'react-router-dom'
import { Leaf, TrendingUp, Users, BarChart3, MessageCircle, Camera, ArrowRight, CheckCircle } from 'lucide-react'

const features = [
  { icon: TrendingUp,    title: 'Real-Time Market Prices',     desc: 'Get current mandi prices for cotton and groundnut across all Gujarat mandis.' },
  { icon: BarChart3,     title: 'AI Price Forecasting',        desc: 'AI predicts short-term price trends with confidence levels and key factors.' },
  { icon: Users,         title: 'Direct Buyer Connection',     desc: 'AI matches your crop with the most suitable buyers — no middlemen.' },
  { icon: Camera,        title: 'AI Quality Grading',          desc: 'Upload a crop photo for AI-assisted quality estimation.' },
  { icon: MessageCircle, title: 'Gujarati AI Assistant',       desc: 'Ask questions in Gujarati or English. Powered by IBM Granite LLM.' },
  { icon: BarChart3,     title: 'Income Analytics',            desc: 'Track your sales, expenses, and profits with AI-generated insights.' },
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-white">
      {/* Navbar */}
      <nav className="border-b border-gray-100 px-6 py-4 flex items-center justify-between max-w-6xl mx-auto">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-green-600 rounded-lg flex items-center justify-center">
            <Leaf size={18} className="text-white" />
          </div>
          <span className="font-bold text-gray-900">AgriConnect</span>
        </div>
        <div className="flex gap-3">
          <Link to="/login" className="btn-secondary text-sm">Login</Link>
          <Link to="/register" className="btn-primary text-sm">Get Started</Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="max-w-4xl mx-auto text-center px-6 pt-20 pb-16">
        <div className="inline-flex items-center gap-2 bg-green-50 text-green-700 text-xs font-semibold px-3 py-1.5 rounded-full border border-green-100 mb-6">
          <Leaf size={12} />
          Gujarat AgriTech Platform · Powered by IBM Granite AI
        </div>
        <h1 className="text-4xl md:text-5xl font-extrabold text-gray-900 mb-5 leading-tight">
          Sell Smarter. Earn Better.<br />
          <span className="text-green-600">Farm with AI.</span>
        </h1>
        <p className="text-lg text-gray-500 mb-8 max-w-2xl mx-auto">
          AI-powered market intelligence and direct buyer connections for Gujarat's
          cotton and groundnut farmers.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/register" className="btn-primary flex items-center gap-2 justify-center text-base px-7 py-3">
            Get Started Free <ArrowRight size={18} />
          </Link>
          <Link to="/login" className="btn-secondary flex items-center gap-2 justify-center text-base px-7 py-3">
            Explore Market Prices
          </Link>
        </div>
        <p className="text-xs text-gray-400 mt-4">Demo credentials: demo.farmer@agriplatform.in / Demo@1234</p>
      </section>

      {/* AI principle */}
      <section className="bg-green-50 border-y border-green-100 py-8">
        <div className="max-w-3xl mx-auto text-center px-6">
          <p className="text-green-800 font-semibold text-lg">
            "AI predicts. AI analyzes. AI connects. AI assists. <span className="text-green-600">Humans decide.</span>"
          </p>
          <p className="text-green-600 text-sm mt-2">
            All AI recommendations are advisory. Final decisions always remain with the farmer.
          </p>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-5xl mx-auto px-6 py-16">
        <h2 className="text-2xl font-bold text-center text-gray-900 mb-10">Everything a farmer needs</h2>
        <div className="grid md:grid-cols-3 gap-5">
          {features.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card hover:shadow-md transition-shadow">
              <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mb-3">
                <Icon size={20} className="text-green-700" />
              </div>
              <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
              <p className="text-sm text-gray-500">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Demo badge */}
      <section className="max-w-3xl mx-auto px-6 pb-16 text-center">
        <div className="demo-banner inline-block">
          ⚠️ This platform operates in Demo Mode — all market data is simulated for demonstration purposes.
        </div>
      </section>

      <footer className="border-t border-gray-100 py-6 text-center text-xs text-gray-400">
        AgriConnect · AI-Powered Cotton & Groundnut Platform · Gujarat, India · Built with IBM Granite &amp; IBM Bob
      </footer>
    </div>
  )
}
