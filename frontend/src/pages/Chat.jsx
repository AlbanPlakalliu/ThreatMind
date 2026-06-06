import { useState } from 'react'
import { queryAI } from '../services/api'
import { Send, Bot, User } from 'lucide-react'

const quickQuestions = [
  'What is a CVE and why is it important?',
  'Explain how ransomware works',
  'What is the MITRE ATT&CK framework?',
  'How does SQL injection work?',
]

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const sendMessage = async (question) => {
    const q = question || input.trim()
    if (!q) return

    setMessages(prev => [...prev, { role: 'user', content: q }])
    setInput('')
    setLoading(true)

    try {
      const res = await queryAI(q)
      setMessages(prev => [...prev, {
        role: 'ai',
        content: res.data.answer,
        meta: {
          model: res.data.model,
          type: res.data.prompt_type,
          time: res.data.timestamp,
        }
      }])
    } catch (_err) {
      setMessages(prev => [...prev, {
        role: 'ai',
        content: 'Error connecting to API. Make sure uvicorn is running.',
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">

      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white">Chat with ThreatMind-AI</h1>
        <p className="text-[#8b949e] text-sm mt-1">
          Ask anything about CVEs, threats, malware, or security incidents
        </p>
      </div>

      {/* Quick Questions */}
      {messages.length === 0 && (
        <div className="mb-6">
          <p className="text-xs text-[#8b949e] uppercase tracking-wider mb-3">
            Quick Questions
          </p>
          <div className="grid grid-cols-2 gap-2">
            {quickQuestions.map((q, i) => (
              <button
                key={i}
                onClick={() => sendMessage(q)}
                className="text-left px-4 py-3 bg-[#161b22] border border-[#30363d] rounded-lg text-sm text-[#8b949e] hover:border-green-700 hover:text-white transition-all"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'ai' && (
              <div className="w-8 h-8 rounded-full bg-green-700 flex items-center justify-center flex-shrink-0">
                <Bot size={16} className="text-white" />
              </div>
            )}
            <div className={`max-w-2xl rounded-lg px-4 py-3 text-sm ${
              msg.role === 'user'
                ? 'bg-[#1f2937] text-white border border-[#30363d]'
                : 'bg-[#161b22] text-[#e6edf3] border border-[#30363d]'
            }`}>
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.meta && (
                <p className="text-xs text-[#8b949e] mt-2 pt-2 border-t border-[#30363d]">
                  {msg.meta.model} · {msg.meta.type} · {msg.meta.time}
                </p>
              )}
            </div>
            {msg.role === 'user' && (
              <div className="w-8 h-8 rounded-full bg-[#30363d] flex items-center justify-center flex-shrink-0">
                <User size={16} className="text-white" />
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-green-700 flex items-center justify-center">
              <Bot size={16} className="text-white" />
            </div>
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-3">
              <div className="flex gap-1">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <div className="w-2 h-2 bg-green-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="flex gap-3 bg-[#161b22] border border-[#30363d] rounded-lg p-3">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && sendMessage()}
          placeholder="Ask ThreatMind-AI a security question..."
          className="flex-1 bg-transparent text-white text-sm outline-none placeholder-[#8b949e]"
        />
        <button
          onClick={() => sendMessage()}
          disabled={loading || !input.trim()}
          className="w-8 h-8 bg-green-700 rounded-lg flex items-center justify-center hover:bg-green-600 disabled:opacity-40 transition-all"
        >
          <Send size={15} className="text-white" />
        </button>
      </div>
    </div>
  )
}