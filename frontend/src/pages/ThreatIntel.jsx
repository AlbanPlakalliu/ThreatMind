import { useState } from 'react'
import { checkIP, checkHash, checkURL } from '../services/api'
import { Search, Globe, Hash, Link } from 'lucide-react'

function VerdictBadge({ verdict }) {
  if (!verdict) return null
  if (verdict.includes('MALICIOUS'))
    return <span className="px-3 py-1 rounded-full text-xs font-bold bg-red-900/50 border border-red-600 text-red-400">🚨 MALICIOUS</span>
  if (verdict.includes('SUSPICIOUS'))
    return <span className="px-3 py-1 rounded-full text-xs font-bold bg-yellow-900/50 border border-yellow-600 text-yellow-400">⚠️ SUSPICIOUS</span>
  return <span className="px-3 py-1 rounded-full text-xs font-bold bg-green-900/50 border border-green-600 text-green-400">✅ CLEAN</span>
}

function MetricCard({ label, value }) {
  return (
    <div className="bg-[#0d1117] border border-[#30363d] rounded-lg p-4 text-center">
      <p className="text-white font-bold text-2xl">{value}</p>
      <p className="text-[#8b949e] text-xs mt-1">{label}</p>
    </div>
  )
}

export default function ThreatIntel() {
  const [activeTab, setActiveTab] = useState('ip')
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const tabs = [
    { id: 'ip',   label: 'IP Address', icon: Globe, placeholder: 'e.g. 8.8.8.8' },
    { id: 'hash', label: 'File Hash',  icon: Hash,  placeholder: 'e.g. 44d88612fea8a8f36de82e1278abb02f' },
    { id: 'url',  label: 'URL',        icon: Link,  placeholder: 'e.g. https://suspicious-site.com' },
  ]

  const handleCheck = async () => {
    if (!input.trim()) return
    setLoading(true)
    setResult(null)
    setError(null)

    try {
      let res
      if (activeTab === 'ip')   res = await checkIP(input.trim())
      if (activeTab === 'hash') res = await checkHash(input.trim())
      if (activeTab === 'url')  res = await checkURL(input.trim())
      setResult(res.data)
    } catch {
      setError('Check failed. Make sure the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const currentTab = tabs.find(t => t.id === activeTab)

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white">Threat Intelligence</h1>
        <p className="text-[#8b949e] text-sm mt-1">
          Real-time IOC analysis powered by VirusTotal
        </p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-[#161b22] border border-[#30363d] rounded-lg p-1 mb-6 w-fit">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => { setActiveTab(id); setResult(null); setInput('') }}
            className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm transition-all ${
              activeTab === id
                ? 'bg-green-700 text-white font-medium'
                : 'text-[#8b949e] hover:text-white'
            }`}
          >
            <Icon size={15} />
            {label}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6 mb-6">
        <p className="text-white font-medium text-sm mb-3">{currentTab.label} Lookup</p>
        <div className="flex gap-3">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleCheck()}
            placeholder={currentTab.placeholder}
            className="flex-1 bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-green-700 transition-all"
          />
          <button
            onClick={handleCheck}
            disabled={loading || !input.trim()}
            className="flex items-center gap-2 px-5 py-2.5 bg-green-700 text-white text-sm rounded-lg hover:bg-green-600 disabled:opacity-50 transition-all"
          >
            <Search size={16} />
            {loading ? 'Checking...' : 'Analyze'}
          </button>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-[#161b22] border border-red-700 rounded-lg p-4 mb-4">
          <p className="text-red-400 text-sm">{error}</p>
        </div>
      )}

      {/* Result */}
      {result && (
        <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <p className="text-white font-medium">
              Result for <code className="text-green-400 bg-[#0d1117] px-2 py-0.5 rounded text-sm">
                {result.ip || result.hash?.slice(0, 20) + '...' || result.url}
              </code>
            </p>
            <VerdictBadge verdict={result.verdict} />
          </div>

          {/* IP Result */}
          {activeTab === 'ip' && (
            <>
              <div className="grid grid-cols-4 gap-3 mb-4">
                <MetricCard label="Malicious Engines" value={result.malicious_engines ?? 0} />
                <MetricCard label="Suspicious Engines" value={result.suspicious_engines ?? 0} />
                <MetricCard label="Clean Engines" value={result.clean_engines ?? 0} />
                <MetricCard label="Reputation" value={result.reputation ?? 0} />
              </div>
              <div className="bg-[#0d1117] rounded-lg p-4 text-sm">
                <p className="text-[#8b949e]">
                  Country: <span className="text-white">{result.country}</span>
                  &nbsp;·&nbsp;
                  Owner: <span className="text-white">{result.owner}</span>
                </p>
              </div>
            </>
          )}

          {/* Hash Result */}
          {activeTab === 'hash' && (
            <>
              <div className="grid grid-cols-2 gap-3 mb-4">
                <MetricCard label="Malicious Engines" value={result.malicious_engines ?? 0} />
                <MetricCard label="File Size" value={`${result.file_size ?? 0} bytes`} />
              </div>
              <div className="bg-[#0d1117] rounded-lg p-4 text-sm space-y-1">
                <p className="text-[#8b949e]">Name: <span className="text-white">{result.file_name}</span></p>
                <p className="text-[#8b949e]">Type: <span className="text-white">{result.file_type}</span></p>
                <p className="text-[#8b949e]">Threat: <span className="text-red-400">{result.threat_label}</span></p>
                {result.tags?.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-2">
                    {result.tags.map(tag => (
                      <span key={tag} className="text-xs bg-[#161b22] border border-[#30363d] text-[#8b949e] px-2 py-0.5 rounded">
                        {tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}

          {/* URL Result */}
          {activeTab === 'url' && (
            <div className="grid grid-cols-2 gap-3">
              <MetricCard label="Malicious Engines" value={result.malicious_engines ?? 0} />
              <MetricCard label="Reputation" value={result.reputation ?? 0} />
            </div>
          )}
        </div>
      )}
    </div>
  )
}