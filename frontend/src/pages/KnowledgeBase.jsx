import { useState, useEffect } from 'react'
import { getStats, deleteDocument } from '../services/api'
import { Database, Trash2, RefreshCw } from 'lucide-react'

export default function KnowledgeBase() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [deleteFile, setDeleteFile] = useState('')
  const [deleteLoading, setDeleteLoading] = useState(false)
  const [deleteResult, setDeleteResult] = useState(null)
  const [error, setError] = useState(null)

  const fetchStats = async () => {
    setLoading(true)
    try {
      const res = await getStats()
      setStats(res.data)
    } catch {
      setError('Failed to fetch stats.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchStats() }, [])

  const handleDelete = async () => {
    if (!deleteFile.trim()) return
    setDeleteLoading(true)
    setDeleteResult(null)

    try {
      const res = await deleteDocument(deleteFile.trim())
      setDeleteResult(res.data)
      setDeleteFile('')
      fetchStats()
    } catch {
      setDeleteResult({ error: 'Delete failed.' })
    } finally {
      setDeleteLoading(false)
    }
  }

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Knowledge Base</h1>
          <p className="text-[#8b949e] text-sm mt-1">
            Manage documents stored in ChromaDB
          </p>
        </div>
        <button
          onClick={fetchStats}
          className="flex items-center gap-2 px-4 py-2 bg-[#161b22] border border-[#30363d] text-[#8b949e] text-sm rounded-lg hover:text-white hover:border-green-700 transition-all"
        >
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6 text-center">
          <Database size={24} className="text-green-500 mx-auto mb-2" />
          <p className="text-white font-bold text-3xl">
            {loading ? '...' : stats?.total_chunks ?? 0}
          </p>
          <p className="text-[#8b949e] text-sm mt-1">Total Chunks</p>
        </div>

        <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6 text-center">
          <p className="text-white font-bold text-lg mt-4">
            {loading ? '...' : stats?.collection_name ?? 'unknown'}
          </p>
          <p className="text-[#8b949e] text-sm mt-1">Collection Name</p>
        </div>

        <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6 text-center">
          <div className="w-3 h-3 rounded-full bg-green-500 mx-auto mb-4 mt-2" />
          <p className="text-green-400 font-bold text-lg">Active</p>
          <p className="text-[#8b949e] text-sm mt-1">Status</p>
        </div>
      </div>

      {/* Delete Section */}
      <div className="bg-[#161b22] border border-[#30363d] rounded-xl p-6">
        <div className="flex items-center gap-2 mb-4">
          <Trash2 size={18} className="text-red-500" />
          <p className="text-white font-medium">Delete Document</p>
        </div>
        <p className="text-[#8b949e] text-sm mb-4">
          Remove all chunks of a specific document from the knowledge base.
        </p>

        <div className="flex gap-3">
          <input
            type="text"
            value={deleteFile}
            onChange={e => setDeleteFile(e.target.value)}
            placeholder="e.g. cybersec_test.txt"
            className="flex-1 bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2.5 text-white text-sm outline-none placeholder-[#8b949e] focus:border-red-700 transition-all"
          />
          <button
            onClick={handleDelete}
            disabled={deleteLoading || !deleteFile.trim()}
            className="flex items-center gap-2 px-5 py-2.5 bg-red-800 text-white text-sm rounded-lg hover:bg-red-700 disabled:opacity-50 transition-all"
          >
            <Trash2 size={15} />
            {deleteLoading ? 'Deleting...' : 'Delete'}
          </button>
        </div>

        {deleteResult && !deleteResult.error && (
          <div className="mt-3 bg-[#0d1117] border border-green-700 rounded-lg p-3">
            <p className="text-green-400 text-sm">
              ✅ Deleted <strong>{deleteResult.chunks_deleted}</strong> chunks for <code className="text-green-300">{deleteResult.filename}</code>
            </p>
          </div>
        )}

        {deleteResult?.error && (
          <div className="mt-3 bg-[#0d1117] border border-red-700 rounded-lg p-3">
            <p className="text-red-400 text-sm">❌ {deleteResult.error}</p>
          </div>
        )}
      </div>

      {error && (
        <div className="mt-4 bg-[#161b22] border border-red-700 rounded-lg p-4">
          <p className="text-red-400 text-sm">{error}</p>
        </div>
      )}
    </div>
  )
}