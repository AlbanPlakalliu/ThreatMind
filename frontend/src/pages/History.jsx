import { useState, useEffect } from 'react'
import axios from 'axios'
import { MessageSquare, FileText, Database, Clock, ChevronDown, ChevronUp } from 'lucide-react'

const API = axios.create({ baseURL: 'http://127.0.0.1:8000' })

export default function History() {
  const [activeTab, setActiveTab] = useState('chats')
  const [chats, setChats] = useState([])
  const [reports, setReports] = useState([])
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState(null)

  useEffect(() => {
    fetchAll()
  }, [])

  const fetchAll = async () => {
    setLoading(true)
    try {
      const [c, r, d] = await Promise.all([
        API.get('/history/chats'),
        API.get('/history/reports'),
        API.get('/history/documents')
      ])
      setChats(c.data)
      setReports(r.data)
      setDocuments(d.data)
    } catch {
      console.error('Failed to fetch history')
    } finally {
      setLoading(false)
    }
  }

  const severityColors = {
    Critical: 'text-red-400 border-red-700 bg-red-900/20',
    High: 'text-orange-400 border-orange-700 bg-orange-900/20',
    Medium: 'text-yellow-400 border-yellow-700 bg-yellow-900/20',
    Low: 'text-green-400 border-green-700 bg-green-900/20',
  }

  const tabs = [
    { id: 'chats', label: 'Chat History', icon: MessageSquare, count: chats.length },
    { id: 'reports', label: 'Incident Reports', icon: FileText, count: reports.length },
    { id: 'documents', label: 'Documents', icon: Database, count: documents.length },
  ]

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">History</h1>
          <p className="text-[#8b949e] text-sm mt-1">
            All activity stored in PostgreSQL
          </p>
        </div>
        <button
          onClick={fetchAll}
          className="px-4 py-2 bg-[#161b22] border border-[#30363d] text-[#8b949e] text-sm rounded-lg hover:text-white hover:border-green-700 transition-all"
        >
          Refresh
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-[#161b22] border border-[#30363d] rounded-lg p-1 mb-6 w-fit">
        {tabs.map(({ id, label, icon: Icon, count }) => (
          <button
            key={id}
            onClick={() => setActiveTab(id)}
            className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm transition-all ${
              activeTab === id
                ? 'bg-green-700 text-white font-medium'
                : 'text-[#8b949e] hover:text-white'
            }`}
          >
            <Icon size={15} />
            {label}
            <span className={`text-xs px-1.5 py-0.5 rounded-full ${
              activeTab === id ? 'bg-green-600' : 'bg-[#30363d]'
            }`}>
              {count}
            </span>
          </button>
        ))}
      </div>

      {loading ? (
        <div className="text-[#8b949e] text-sm">Loading...</div>
      ) : (
        <>
          {/* Chat History */}
          {activeTab === 'chats' && (
            <div className="space-y-3">
              {chats.length === 0 && (
                <p className="text-[#8b949e] text-sm">No chat history yet.</p>
              )}
              {chats.map((chat) => (
                <div key={chat.id} className="bg-[#161b22] border border-[#30363d] rounded-xl overflow-hidden">
                  <button
                    onClick={() => setExpanded(expanded === chat.id ? null : chat.id)}
                    className="w-full flex items-center justify-between p-4 hover:bg-[#1f2937] transition-all"
                  >
                    <div className="flex items-center gap-3 text-left">
                      <MessageSquare size={16} className="text-green-500 flex-shrink-0" />
                      <div>
                        <p className="text-white text-sm font-medium line-clamp-1">
                          {chat.question}
                        </p>
                        <div className="flex items-center gap-2 mt-1">
                          <Clock size={11} className="text-[#8b949e]" />
                          <span className="text-xs text-[#8b949e]">{chat.timestamp}</span>
                          <span className="text-xs bg-[#0d1117] border border-[#30363d] text-green-400 px-2 py-0.5 rounded">
                            {chat.prompt_type}
                          </span>
                        </div>
                      </div>
                    </div>
                    {expanded === chat.id
                      ? <ChevronUp size={16} className="text-[#8b949e]" />
                      : <ChevronDown size={16} className="text-[#8b949e]" />
                    }
                  </button>
                  {expanded === chat.id && (
                    <div className="px-4 pb-4 border-t border-[#30363d]">
                      <p className="text-xs text-[#8b949e] uppercase tracking-wider mt-3 mb-2">Answer</p>
                      <p className="text-[#e6edf3] text-sm leading-relaxed whitespace-pre-wrap">
                        {chat.answer}
                      </p>
                      <p className="text-xs text-[#8b949e] mt-3">Model: {chat.model}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Incident Reports */}
          {activeTab === 'reports' && (
            <div className="space-y-3">
              {reports.length === 0 && (
                <p className="text-[#8b949e] text-sm">No incident reports yet.</p>
              )}
              {reports.map((report) => (
                <div key={report.id} className="bg-[#161b22] border border-[#30363d] rounded-xl p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <FileText size={16} className="text-green-500" />
                      <div>
                        <p className="text-white text-sm font-medium">{report.title}</p>
                        <div className="flex items-center gap-2 mt-1">
                          <Clock size={11} className="text-[#8b949e]" />
                          <span className="text-xs text-[#8b949e]">{report.timestamp}</span>
                        </div>
                      </div>
                    </div>
                    <span className={`text-xs font-bold border px-3 py-1 rounded-full ${severityColors[report.severity] || 'text-gray-400 border-gray-700'}`}>
                      {report.severity}
                    </span>
                  </div>
                  {report.affected_systems && (
                    <p className="text-xs text-[#8b949e] mt-2 ml-7">
                      Affected: {report.affected_systems}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Documents */}
          {activeTab === 'documents' && (
            <div className="space-y-3">
              {documents.length === 0 && (
                <p className="text-[#8b949e] text-sm">No documents uploaded yet.</p>
              )}
              {documents.map((doc) => (
                <div key={doc.id} className="bg-[#161b22] border border-[#30363d] rounded-xl p-4 flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <Database size={16} className="text-green-500" />
                    <div>
                      <p className="text-white text-sm font-medium">{doc.filename}</p>
                      <div className="flex items-center gap-2 mt-1">
                        <Clock size={11} className="text-[#8b949e]" />
                        <span className="text-xs text-[#8b949e]">{doc.timestamp}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xs bg-[#0d1117] border border-[#30363d] text-green-400 px-2 py-1 rounded">
                      {doc.doc_type}
                    </span>
                    <span className="text-xs text-[#8b949e]">
                      {doc.chunks_added} chunks
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}