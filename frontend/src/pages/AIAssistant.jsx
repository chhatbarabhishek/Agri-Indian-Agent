import { useState, useRef, useEffect } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Send, MessageCircle, Bot, User } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { chatService } from '@/services/services'

export default function AIAssistant() {
  const { t, i18n } = useTranslation()
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: i18n.language === 'gu'
        ? 'નમસ્તે! હું AgriConnect AI સહાયક છું. આજે કપાસ અથવા મગફળી વિશે શું જાણવું છે?'
        : 'Hello! I\'m your AgriConnect AI Assistant powered by IBM Granite. Ask me about cotton/groundnut prices, selling advice, or buyer connections.',
    }
  ])
  const [sessionId, setSessionId] = useState(null)
  const bottomRef = useRef(null)

  const { mutate, isPending } = useMutation({
    mutationFn: chatService.sendMessage,
    onSuccess: (data) => {
      setSessionId(data.session_id)
      setMessages(prev => [...prev, { role: 'assistant', content: data.response, is_demo: data.is_demo }])
    },
    onError: () => {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I could not process your request. Please try again.' }])
    },
  })

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = () => {
    const msg = input.trim()
    if (!msg || isPending) return
    setMessages(prev => [...prev, { role: 'user', content: msg }])
    setInput('')
    mutate({ message: msg, session_id: sessionId, lang: i18n.language })
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  return (
    <div className="max-w-3xl mx-auto flex flex-col h-[calc(100vh-120px)]">
      {/* Header */}
      <div className="card mb-4 flex items-center gap-3">
        <div className="w-9 h-9 bg-purple-100 rounded-lg flex items-center justify-center">
          <Bot size={18} className="text-purple-700" />
        </div>
        <div>
          <p className="font-semibold text-gray-900">{t('chatbot.title')}</p>
          <p className="text-xs text-gray-400">{t('chatbot.demo_info')}</p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-3 px-1 mb-4">
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-2 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
            <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 mt-1 ${msg.role === 'user' ? 'bg-green-100' : 'bg-purple-100'}`}>
              {msg.role === 'user' ? <User size={14} className="text-green-700" /> : <Bot size={14} className="text-purple-700" />}
            </div>
            <div className={`max-w-[80%] rounded-xl px-4 py-3 text-sm ${
              msg.role === 'user'
                ? 'bg-green-600 text-white rounded-tr-none'
                : 'bg-white border border-gray-100 text-gray-800 rounded-tl-none shadow-sm'
            }`}>
              {msg.content}
              {msg.is_demo && (
                <p className="text-xs opacity-60 mt-1">⚠️ Demo mode</p>
              )}
            </div>
          </div>
        ))}
        {isPending && (
          <div className="flex gap-2">
            <div className="w-7 h-7 rounded-full bg-purple-100 flex items-center justify-center">
              <Bot size={14} className="text-purple-700" />
            </div>
            <div className="bg-white border border-gray-100 rounded-xl rounded-tl-none px-4 py-3 text-sm text-gray-400 shadow-sm">
              Thinking...
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="card p-3 flex gap-2">
        <textarea
          rows={1}
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder={t('chatbot.placeholder')}
          className="flex-1 resize-none border-0 outline-none text-sm text-gray-800 placeholder-gray-400"
        />
        <button
          onClick={handleSend}
          disabled={isPending || !input.trim()}
          className="w-9 h-9 bg-green-600 hover:bg-green-700 disabled:opacity-40 text-white rounded-lg flex items-center justify-center transition-colors"
        >
          <Send size={15} />
        </button>
      </div>

      {/* Suggested questions */}
      <div className="mt-2 flex flex-wrap gap-2">
        {[
          "What is today's cotton price?",
          "Should I sell or store my groundnut?",
          "Find buyers near Rajkot",
          "Compare mandi prices",
        ].map(q => (
          <button key={q} onClick={() => setInput(q)}
            className="text-xs px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-full transition-colors">
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}
