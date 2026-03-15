import { useState } from 'react'
import { Upload, FileText, AlertTriangle, Users, GitBranch, Loader2, CheckCircle2, Clock, Target, TrendingUp, Calendar, Zap, Shield } from 'lucide-react'
import axios from 'axios'
import './App.css'

interface ActionItem {
  id: string
  description: string
  owner: string
  deadline: string
  priority: string
  status: string
}

interface Risk {
  id: string
  description: string
  severity: string
  impact: string
  mitigation: string
}

interface Summary {
  stakeholder_name: string
  role: string
  summary: string
  key_points: string[]
  action_count: number
}

interface AnalysisResult {
  document_id: string
  document_name: string
  action_items: ActionItem[]
  risks: Risk[]
  summaries: Summary[]
  workflow: {
    nodes: any[]
    edges: any[]
  }
}

function App() {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [activeTab, setActiveTab] = useState('overview')

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post('http://localhost:8000/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setResult(response.data)
      setActiveTab('actions')
    } catch (error) {
      console.error('Upload failed:', error)
      alert('Upload failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'high': return 'bg-red-100 text-red-800'
      case 'medium': return 'bg-yellow-100 text-yellow-800'
      case 'low': return 'bg-green-100 text-green-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high': return 'border-red-500 bg-red-50'
      case 'medium': return 'border-yellow-500 bg-yellow-50'
      case 'low': return 'border-green-500 bg-green-50'
      default: return 'border-gray-500 bg-gray-50'
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center gap-3">
            <GitBranch className="w-8 h-8 text-blue-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">WorkflowLens AI</h1>
              <p className="text-sm text-gray-600">Powered by Amazon Nova</p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Upload Section */}
        {!result && (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <Upload className="w-16 h-16 text-blue-600 mx-auto mb-4" />
            <h2 className="text-2xl font-bold mb-2">Upload Meeting Notes</h2>
            <p className="text-gray-600 mb-6">
              Upload your meeting documents (TXT, DOCX) and let AI extract action items, workflows, and risks
            </p>

            <div className="max-w-md mx-auto">
              <input
                type="file"
                onChange={handleFileChange}
                accept=".txt,.docx"
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 mb-4"
              />

              {file && (
                <div className="flex items-center justify-center gap-2 mb-4 text-sm text-gray-600">
                  <FileText className="w-4 h-4" />
                  <span>{file.name}</span>
                </div>
              )}

              <button
                onClick={handleUpload}
                disabled={!file || loading}
                className="w-full bg-blue-600 text-white py-3 px-6 rounded-md font-semibold hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Analyzing with Nova AI...
                  </>
                ) : (
                  <>
                    <Upload className="w-5 h-5" />
                    Analyze Document
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {/* Results Section */}
        {result && (
          <div className="space-y-6">
            {/* Header */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">{result.document_name}</h2>
                  <p className="text-sm text-gray-600">Document ID: {result.document_id}</p>
                </div>
                <button
                  onClick={() => { setResult(null); setFile(null) }}
                  className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200"
                >
                  Upload New
                </button>
              </div>

              {/* Stats */}
              <div className="grid grid-cols-3 gap-4 mt-6">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-3xl font-bold text-blue-600">{result.action_items.length}</div>
                  <div className="text-sm text-gray-600">Action Items</div>
                </div>
                <div className="text-center p-4 bg-red-50 rounded-lg">
                  <div className="text-3xl font-bold text-red-600">{result.risks.length}</div>
                  <div className="text-sm text-gray-600">Risks</div>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-3xl font-bold text-green-600">{result.summaries.length}</div>
                  <div className="text-sm text-gray-600">Summaries</div>
                </div>
              </div>
            </div>

            {/* Tabs */}
            <div className="bg-white rounded-lg shadow-md">
              <div className="border-b flex">
                {['actions', 'risks', 'summaries'].map((tab) => (
                  <button
                    key={tab}
                    onClick={() => setActiveTab(tab)}
                    className={`px-6 py-3 font-semibold capitalize ${
                      activeTab === tab
                        ? 'border-b-2 border-blue-600 text-blue-600'
                        : 'text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    {tab}
                  </button>
                ))}
              </div>

              <div className="p-6">
                {/* Action Items Tab */}
                {activeTab === 'actions' && (
                  <div className="space-y-4">
                    <h3 className="text-xl font-bold mb-4">Action Items</h3>
                    {result.action_items.map((item) => (
                      <div key={item.id} className="border rounded-lg p-4 hover:shadow-md transition">
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-3 mb-2">
                              <span className="text-sm font-mono text-gray-500">{item.id}</span>
                              <span className={`px-2 py-1 rounded text-xs font-semibold ${getPriorityColor(item.priority)}`}>
                                {item.priority}
                              </span>
                            </div>
                            <h4 className="font-semibold text-lg mb-2">{item.description}</h4>
                            <div className="flex gap-4 text-sm text-gray-600">
                              <div><strong>Owner:</strong> {item.owner}</div>
                              <div><strong>Deadline:</strong> {item.deadline}</div>
                              <div><strong>Status:</strong> {item.status}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {/* Risks Tab */}
                {activeTab === 'risks' && (
                  <div className="space-y-4">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <AlertTriangle className="w-6 h-6 text-red-600" />
                      Risks & Blockers
                    </h3>
                    {result.risks.map((risk) => (
                      <div key={risk.id} className={`border-l-4 rounded-lg p-4 ${getSeverityColor(risk.severity)}`}>
                        <div className="flex items-start gap-3">
                          <AlertTriangle className="w-5 h-5 text-red-600 mt-1" />
                          <div className="flex-1">
                            <div className="flex items-center gap-3 mb-2">
                              <span className="text-sm font-mono text-gray-600">{risk.id}</span>
                              <span className="text-xs font-semibold uppercase">{risk.severity} Severity</span>
                            </div>
                            <h4 className="font-semibold text-lg mb-2">{risk.description}</h4>
                            <div className="space-y-2 text-sm">
                              <div><strong>Impact:</strong> {risk.impact}</div>
                              <div className="bg-white p-3 rounded border">
                                <strong>Mitigation:</strong> {risk.mitigation}
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {/* Summaries Tab */}
                {activeTab === 'summaries' && (
                  <div className="space-y-6">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <Users className="w-6 h-6 text-green-600" />
                      Stakeholder Summaries
                    </h3>
                    {result.summaries.map((summary, idx) => (
                      <div key={idx} className="border rounded-lg p-5 bg-gradient-to-r from-blue-50 to-white">
                        <div className="flex items-start justify-between mb-3">
                          <div>
                            <h4 className="text-xl font-bold text-gray-900">{summary.stakeholder_name}</h4>
                            <p className="text-sm text-gray-600">{summary.role}</p>
                          </div>
                          <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-semibold">
                            {summary.action_count} {summary.action_count === 1 ? 'action' : 'actions'}
                          </span>
                        </div>
                        <p className="text-gray-700 mb-4">{summary.summary}</p>
                        <div className="bg-white rounded-lg p-4 border">
                          <h5 className="font-semibold mb-2">Key Points:</h5>
                          <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
                            {summary.key_points.map((point, i) => (
                              <li key={i}>{point}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="mt-16 py-6 border-t bg-white">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-gray-600">
          <p>WorkflowLens AI - Powered by Amazon Nova Pro & Lite</p>
          <p className="mt-1">Built for Amazon Nova Hackathon 2026</p>
        </div>
      </footer>
    </div>
  )
}

export default App
