import { useState } from 'react'
import { generateReport } from '../services/api'
import { FileText, Download, AlertTriangle } from 'lucide-react'

function VerdictBadge({ verdict }) {
  if (!verdict) return null
  if (verdict.includes('MALICIOUS'))
    return <span className="px-2 py-0.5 rounded text-xs font-bold bg-red-900/50 border border-red-600 text-red-400">🚨 MALICIOUS</span>
  if (verdict.includes('SUSPICIOUS'))
    return <span className="px-2 py-0.5 rounded text-xs font-bold bg-yellow-900/50 border border-yellow-600 text-yellow-400">⚠️ SUSPICIOUS</span>
  return <span className="px-2 py-0.5 rounded text-xs font-bold bg-green-900/50 border border-green-600 text-green-400">✅ CLEAN</span>
}

export default function IncidentReport() {
  const [form, setForm] = useState({
    title: '',
    severity: 'Critical',
    affected_systems: '',
    description: '',
    raw_logs: '',
  })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleChange = (e) => {
    setForm(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  const handleGenerate = async () => {
    if (!form.title || !form.description) return
    setLoading(true)
    setResult(null)
    setError(null)

    try {
      const res = await generateReport(form)
      setResult(res.data)
    } catch {
      setError('Report generation failed. Make sure the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    if (!result) return
    const text = `THREATMIND-AI INCIDENT REPORT\n${'='.repeat(50)}\nTitle: ${result.title}\nSeverity: ${result.severity}\nGenerated: ${result.timestamp}\n${'='.repeat(50)}\n\n${result.report}`
    const blob = new Blob([text], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `incident_report_${Date.now()}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }

  const severityColors = {
    Critical: 'text-red-400 border-red-700',
    High: 'text-orange-400 border-orange-700',
    Medium: 'text-yellow-400 border-yellow-700',
    Low: 'text-green-400 border-green-700',
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white">Incident Report Generator</h1>
        <p className="text-[#8b949e] text-sm mt-1">
          AI-powered reports with automatic IOC analysis and MITRE ATT&CK mapping
        </p>
      </div>

      <div className="grid grid-cols-3 gap-6">

        {/* Form */}
        <div className="col-span-2 space-y-4">

          {/* Title */}
          <div>
            <label className="text-xs text-[#8b949e] uppercase tracking-wider mb-1.5 block">
              Incident Title
            </label>
            <input
              name="title"
              value={form.title}
              onChange={handleChange}
              placeholder="e.g. Ransomware Attack on Web Server"
              className="w-full bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-green-700 transition-all"
            />
          </div>

          {/* Severity + Affected */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-[#8b949e] uppercase tracking-wider mb-1.5 block">
                Severity
              </label>
              <select
                name="severity"
                value={form.severity}
                onChange={handleChange}
                className="w-full bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none focus:border-green-700 transition-all"
              >
                {['Critical', 'High', 'Medium', 'Low'].map(s => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs text-[#8b949e] uppercase tracking-wider mb-1.5 block">
                Affected Systems
              </label>
              <input
                name="affected_systems"
                value={form.affected_systems}
                onChange={handleChange}
                placeholder="e.g. Web Server, DB Server"
                className="w-full bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-green-700 transition-all"
              />
            </div>
          </div>

          {/* Description */}
          <div>
            <label className="text-xs text-[#8b949e] uppercase tracking-wider mb-1.5 block">
              Incident Description
            </label>
            <textarea
              name="description"
              value={form.description}
              onChange={handleChange}
              rows={5}
              placeholder="What happened, when, and how was it detected? Include any suspicious IPs or file hashes..."
              className="w-full bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-green-700 transition-all resize-none"
            />
          </div>

          {/* Logs */}
          <div>
            <label className="text-xs text-[#8b949e] uppercase tracking-wider mb-1.5 block">
              Raw Logs / Evidence <span className="text-[#8b949e] normal-case">(optional)</span>
            </label>
            <textarea
              name="raw_logs"
              value={form.raw_logs}
              onChange={handleChange}
              rows={4}
              placeholder="Paste firewall logs, SIEM alerts, or any raw evidence..."
              className="w-full bg-[#161b22] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-green-700 transition-all resize-none font-mono"
            />
          </div>

          {/* Generate Button */}
          <button
            onClick={handleGenerate}
            disabled={loading || !form.title || !form.description}
            className="w-full flex items-center justify-center gap-2 py-3 bg-green-700 text-white font-medium rounded-lg hover:bg-green-600 disabled:opacity-50 transition-all"
          >
            <FileText size={18} />
            {loading ? 'Generating report... (30-60 seconds)' : 'Generate Report'}
          </button>

          {/* Error */}
          {error && (
            <div className="bg-[#161b22] border border-red-700 rounded-lg p-4 flex items-center gap-2">
              <AlertTriangle size={16} className="text-red-500" />
              <p className="text-red-400 text-sm">{error}</p>
            </div>
          )}

          {/* Result */}
          {result && (
            <div className="bg-[#161b22] border border-green-700 rounded-xl p-6 space-y-4">

              {/* Report Header */}
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-white font-bold text-lg">{result.title}</p>
                  <p className="text-xs text-[#8b949e] mt-0.5">{result.timestamp}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-xs font-bold border px-3 py-1 rounded-full ${severityColors[result.severity]}`}>
                    {result.severity}
                  </span>
                  <button
                    onClick={handleDownload}
                    className="flex items-center gap-2 px-3 py-1.5 bg-[#0d1117] border border-[#30363d] text-white text-xs rounded-lg hover:border-green-700 transition-all"
                  >
                    <Download size={14} />
                    Download
                  </button>
                </div>
              </div>

              {/* IOC Analysis */}
              {result.ioc_analysis?.ips?.length > 0 && (
                <div className="bg-[#0d1117] rounded-lg p-4">
                  <p className="text-xs text-[#8b949e] uppercase tracking-wider mb-3">
                    Automatic IOC Analysis
                  </p>
                  <div className="space-y-2">
                    {result.ioc_analysis.ips.map((ip, i) => (
                      !ip.error && (
                        <div key={i} className="flex items-center gap-3 text-sm">
                          <code className="text-green-400">{ip.ip}</code>
                          <VerdictBadge verdict={ip.verdict} />
                          <span className="text-[#8b949e]">
                            {ip.malicious_engines} engines · {ip.owner}
                          </span>
                        </div>
                      )
                    ))}
                  </div>
                </div>
              )}

              {/* Report Content */}
              <div className="bg-[#0d1117] rounded-lg p-4">
                <p className="text-xs text-[#8b949e] uppercase tracking-wider mb-3">
                  Full Report
                </p>
                <div className="text-sm text-[#e6edf3] whitespace-pre-wrap leading-relaxed">
                  {result.report}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Info Panel */}
        <div className="space-y-4">
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4">
            <p className="text-white font-medium text-sm mb-3">Report Includes</p>
            <div className="space-y-2">
              {[
                'Executive Summary',
                'Timeline of Events',
                'MITRE ATT&CK TTPs',
                'Impact Assessment',
                'IOC Indicators',
                'Remediation Steps',
                'Lessons Learned',
              ].map((item, i) => (
                <div key={i} className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 rounded-full bg-green-500" />
                  <span className="text-[#8b949e] text-xs">{item}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4">
            <p className="text-white font-medium text-sm mb-2">Auto IOC Detection</p>
            <p className="text-[#8b949e] text-xs leading-relaxed">
              The system automatically extracts IP addresses and file hashes from your description and checks them with VirusTotal in real time.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}