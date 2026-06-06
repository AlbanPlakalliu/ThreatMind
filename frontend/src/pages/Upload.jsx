import { useState } from 'react'
import { uploadDocument } from '../services/api'
import { Upload as UploadIcon, FileText, CheckCircle, XCircle } from 'lucide-react'

export default function Upload() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [dragOver, setDragOver] = useState(false)

  const handleFile = (f) => {
    setFile(f)
    setResult(null)
    setError(null)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    const f = e.dataTransfer.files[0]
    if (f) handleFile(f)
  }

  const handleUpload = async () => {
    if (!file) return
    setLoading(true)
    setResult(null)
    setError(null)

    try {
      const res = await uploadDocument(file)
      setResult(res.data)
    } catch {
      setError('Upload failed. Make sure the API is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-white">Upload Documents</h1>
        <p className="text-[#8b949e] text-sm mt-1">
          Add PDFs, TXT logs, or playbooks to the knowledge base
        </p>
      </div>

      <div className="grid grid-cols-3 gap-6">

        {/* Upload Area */}
        <div className="col-span-2 space-y-4">

          {/* Drop Zone */}
          <div
            onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
            onClick={() => document.getElementById('fileInput').click()}
            className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
              dragOver
                ? 'border-green-500 bg-green-500/10'
                : 'border-[#30363d] hover:border-green-700 hover:bg-[#161b22]'
            }`}
          >
            <input
              id="fileInput"
              type="file"
              accept=".pdf,.txt,.log,.json"
              className="hidden"
              onChange={(e) => handleFile(e.target.files[0])}
            />
            <UploadIcon size={40} className="text-[#8b949e] mx-auto mb-4" />
            <p className="text-white font-medium">Drop your file here</p>
            <p className="text-[#8b949e] text-sm mt-1">or click to browse</p>
            <p className="text-xs text-[#8b949e] mt-3">PDF · TXT · LOG · JSON</p>
          </div>

          {/* Selected File */}
          {file && (
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <FileText size={20} className="text-green-500" />
                <div>
                  <p className="text-white text-sm font-medium">{file.name}</p>
                  <p className="text-[#8b949e] text-xs">
                    {(file.size / 1024).toFixed(1)} KB
                  </p>
                </div>
              </div>
              <button
                onClick={handleUpload}
                disabled={loading}
                className="px-4 py-2 bg-green-700 text-white text-sm rounded-lg hover:bg-green-600 disabled:opacity-50 transition-all"
              >
                {loading ? 'Ingesting...' : 'Ingest →'}
              </button>
            </div>
          )}

          {/* Success */}
          {result && (
            <div className="bg-[#161b22] border border-green-700 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-3">
                <CheckCircle size={18} className="text-green-500" />
                <p className="text-green-400 font-medium text-sm">
                  Document ingested successfully
                </p>
              </div>
              <div className="grid grid-cols-3 gap-3">
                <div className="bg-[#0d1117] rounded-lg p-3 text-center">
                  <p className="text-white font-bold text-xl">{result.chunks_added}</p>
                  <p className="text-[#8b949e] text-xs">Chunks Added</p>
                </div>
                <div className="bg-[#0d1117] rounded-lg p-3 text-center">
                  <p className="text-white font-bold text-sm">{result.doc_type}</p>
                  <p className="text-[#8b949e] text-xs">Document Type</p>
                </div>
                <div className="bg-[#0d1117] rounded-lg p-3 text-center">
                  <p className="text-green-400 font-bold text-sm">✓ Done</p>
                  <p className="text-[#8b949e] text-xs">Status</p>
                </div>
              </div>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="bg-[#161b22] border border-red-700 rounded-lg p-4 flex items-center gap-2">
              <XCircle size={18} className="text-red-500" />
              <p className="text-red-400 text-sm">{error}</p>
            </div>
          )}
        </div>

        {/* Info Panel */}
        <div className="space-y-4">
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4">
            <p className="text-white font-medium text-sm mb-3">Supported Formats</p>
            <div className="space-y-2">
              {[
                { ext: 'PDF', desc: 'Reports, playbooks' },
                { ext: 'TXT', desc: 'CVE descriptions' },
                { ext: 'LOG', desc: 'Firewall, SIEM logs' },
                { ext: 'JSON', desc: 'Threat intel feeds' },
              ].map(({ ext, desc }) => (
                <div key={ext} className="flex items-center gap-3">
                  <span className="text-xs bg-[#0d1117] border border-[#30363d] text-green-400 px-2 py-0.5 rounded font-mono">
                    .{ext.toLowerCase()}
                  </span>
                  <span className="text-[#8b949e] text-xs">{desc}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-4">
            <p className="text-white font-medium text-sm mb-2">How it works</p>
            <div className="space-y-2">
              {['Load document', 'Parse & clean', 'Split into chunks', 'Generate embeddings', 'Store in ChromaDB'].map((step, i) => (
                <div key={i} className="flex items-center gap-2">
                  <span className="w-5 h-5 rounded-full bg-green-700 text-white text-xs flex items-center justify-center flex-shrink-0">
                    {i + 1}
                  </span>
                  <span className="text-[#8b949e] text-xs">{step}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}