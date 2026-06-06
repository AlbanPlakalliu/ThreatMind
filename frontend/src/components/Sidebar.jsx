import { useState, useEffect } from 'react'
import { getHealth } from '../services/api'
import {
  MessageSquare, Upload, Shield, FileText, Database, Activity, Clock
} from 'lucide-react'

const navItems = [
  { id: 'chat',      label: 'Chat with AI',       icon: MessageSquare },
  { id: 'upload',    label: 'Upload Documents',    icon: Upload },
  { id: 'threat',    label: 'Threat Intelligence', icon: Shield },
  { id: 'report',    label: 'Incident Report',     icon: FileText },
  { id: 'knowledge', label: 'Knowledge Base',      icon: Database },
  { id: 'history',   label: 'History',             icon: Clock },
]

export default function Sidebar({ activePage, setActivePage }) {
  const [health, setHealth] = useState(null)

  useEffect(() => {
    getHealth()
      .then(r => setHealth(r.data))
      .catch(() => setHealth(null))
  }, [])

  return (
    <div className="w-64 h-screen bg-[#161b22] border-r border-[#30363d] flex flex-col fixed left-0 top-0">

      {/* Logo */}
      <div className="p-6 border-b border-[#30363d]">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-green-700 rounded-lg flex items-center justify-center text-xl">
            🛡️
          </div>
          <div>
            <p className="text-white font-bold text-sm">ThreatMind-AI</p>
            <p className="text-[#8b949e] text-xs">Cybersecurity Platform</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 p-3 space-y-1">
        {navItems.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setActivePage(id)}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all text-left ${
              activePage === id
                ? 'bg-green-700 text-white font-medium'
                : 'text-[#8b949e] hover:bg-[#1f2937] hover:text-white'
            }`}
          >
            <Icon size={17} />
            {label}
          </button>
        ))}
      </nav>

      {/* Status */}
      <div className="p-4 border-t border-[#30363d]">
        <p className="text-xs text-[#8b949e] uppercase tracking-wider mb-3">
          System Status
        </p>
        {health ? (
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-green-500" />
              <span className="text-xs text-green-400">API Online</span>
            </div>
            <div className="flex items-center gap-2">
              <Activity size={12} className="text-[#8b949e]" />
              <span className="text-xs text-[#8b949e]">{health.model}</span>
            </div>
            <div className="bg-[#0d1117] rounded-lg p-3 mt-1">
              <p className="text-xs text-[#8b949e]">Knowledge Base</p>
              <p className="text-white font-bold text-xl">
                {health.knowledge_base?.total_chunks ?? 0}
              </p>
              <p className="text-xs text-[#8b949e]">chunks stored</p>
            </div>
          </div>
        ) : (
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-red-500" />
            <span className="text-xs text-red-400">API Offline</span>
          </div>
        )}
      </div>
    </div>
  )
}