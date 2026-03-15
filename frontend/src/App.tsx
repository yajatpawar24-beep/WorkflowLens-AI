import { useState } from 'react'
import { Upload, FileText, AlertTriangle, Users, GitBranch, Loader2, CheckCircle2, Clock, Target, TrendingUp, Calendar, Zap, Shield, Award, BarChart3, MessageSquare, Send, Sparkles } from 'lucide-react'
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

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  sources?: string[]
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
  const [loadingStep, setLoadingStep] = useState(0)
  const [error, setError] = useState<string | null>(null)

  // Chat state
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [chatInput, setChatInput] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [selectedModel, setSelectedModel] = useState('pro')

  // Add error boundary
  window.onerror = function(message, source, lineno, colno, error) {
    console.error('Global error:', { message, source, lineno, colno, error })
    return false
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setLoadingStep(0)
    setResult(null) // Clear previous results
    setError(null) // Clear previous errors
    const formData = new FormData()
    formData.append('file', file)

    // Simulate progress steps (since we don't have real-time updates from backend)
    const progressInterval = setInterval(() => {
      setLoadingStep(prev => {
        if (prev < 4) return prev + 1
        return prev
      })
    }, 5000) // Advance every 5 seconds

    try {
      console.log('📤 Uploading file:', file.name)

      const response = await axios.post('http://localhost:8000/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000, // 2 minute timeout
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / (progressEvent.total || 1))
          console.log(`Upload progress: ${percentCompleted}%`)
          if (percentCompleted === 100) setLoadingStep(1)
        }
      })

      clearInterval(progressInterval)
      setLoadingStep(5)
      console.log('✅ Upload successful:', response.data)
      console.log('Response keys:', Object.keys(response.data))

      // Check if backend returned an error
      if (response.data.success === false) {
        throw new Error(response.data.error || 'Backend processing failed')
      }

      // Validate response data
      if (!response.data || !response.data.action_items) {
        console.error('Missing action_items in response:', response.data)
        throw new Error('Invalid response format from server - missing action_items')
      }

      console.log(`✅ Found ${response.data.action_items.length} action items`)
      setResult(response.data)
      setActiveTab('overview')
      console.log('✅ State updated successfully')

    } catch (error: any) {
      console.error('❌ Upload failed:', error)

      let errorMessage = 'Upload failed. Please try again.'

      if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timeout. The document analysis is taking longer than expected.'
      } else if (error.response) {
        console.error('Server response:', error.response.data)
        errorMessage = `Server error: ${error.response.data?.detail || error.response.statusText}`
      } else if (error.request) {
        errorMessage = 'No response from server. Please check if the backend is running.'
      } else {
        errorMessage = error.message || 'An unexpected error occurred.'
      }

      setError(errorMessage)
      clearInterval(progressInterval)

    } finally {
      clearInterval(progressInterval)
      setLoading(false)
      setLoadingStep(0)
      console.log('🏁 Upload process completed')
    }
  }

  const handleChat = async () => {
    if (!chatInput.trim() || !result) return

    const userMessage: ChatMessage = { role: 'user', content: chatInput }
    const currentInput = chatInput

    setChatMessages(prev => [...prev, userMessage])
    setChatInput('')
    setChatLoading(true)

    try {
      console.log('📤 Sending chat request:', { document_id: result.document_id, query: currentInput })

      const response = await axios.post('http://localhost:8000/api/chat', {
        document_id: result.document_id,
        query: currentInput,
        model: selectedModel
      }, { timeout: 30000 })

      console.log('✅ Chat response:', response.data)

      if (!response.data || !response.data.answer) {
        throw new Error('Invalid response from chat API')
      }

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: Array.isArray(response.data.sources) ? response.data.sources : []
      }

      setChatMessages(prev => [...prev, assistantMessage])
    } catch (error: any) {
      console.error('❌ Chat error:', error)

      const errorMessage: ChatMessage = {
        role: 'assistant',
        content: `Error: ${error.response?.data?.detail || error.message || 'Failed to get response. Please try again.'}`
      }
      setChatMessages(prev => [...prev, errorMessage])
    } finally {
      setChatLoading(false)
    }
  }

  const getPriorityIcon = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'high': return <Zap className="w-5 h-5 text-red-600" />
      case 'medium': return <Target className="w-5 h-5 text-yellow-600" />
      case 'low': return <Clock className="w-5 h-5 text-green-600" />
      default: return <CheckCircle2 className="w-5 h-5 text-gray-600" />
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'high': return 'priority-high'
      case 'medium': return 'priority-medium'
      case 'low': return 'priority-low'
      default: return 'priority-default'
    }
  }

  const getSeverityBadge = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high': return 'severity-high'
      case 'medium': return 'severity-medium'
      case 'low': return 'severity-low'
      default: return 'severity-default'
    }
  }

  // Calculate stats
  const getStats = () => {
    if (!result) return null

    const highPriority = result.action_items.filter(item => item.priority.toLowerCase() === 'high').length
    const highRisks = result.risks.filter(risk => risk.severity.toLowerCase() === 'high').length
    const uniqueOwners = new Set(result.action_items.map(item => item.owner)).size

    return { highPriority, highRisks, uniqueOwners }
  }

  return (
    <div className="app-container">
      {/* Hero Header with Gradient */}
      <header className="hero-header">
        <div className="header-content">
          <div className="logo-section">
            <div className="logo-icon">
              <GitBranch className="w-10 h-10" />
            </div>
            <div className="logo-text">
              <h1>WorkflowLens AI</h1>
              <p>Powered by Amazon Nova Pro & Lite</p>
            </div>
          </div>
        </div>
      </header>

      <main className="main-content">
        {/* Error Display */}
        {error && !loading && (
          <div className="error-banner">
            <AlertTriangle className="w-5 h-5" />
            <div className="error-content">
              <h4 className="error-title">Error</h4>
              <p className="error-message">{error}</p>
            </div>
            <button onClick={() => setError(null)} className="error-close">✕</button>
          </div>
        )}

        {/* Upload Section */}
        {!result && !loading && (
          <div className="upload-container">
            <div className="upload-card">
              <div className="upload-icon-wrapper">
                <Upload className="upload-icon" />
              </div>

              <h2 className="upload-title">Transform Meeting Notes into Action</h2>
              <p className="upload-subtitle">
                Upload your meeting documents and watch as AI extracts action items, identifies risks,
                and generates personalized summaries for every stakeholder
              </p>

              <div className="features-grid">
                <div className="feature-item">
                  <CheckCircle2 className="feature-icon" />
                  <span>Automatic Action Extraction</span>
                </div>
                <div className="feature-item">
                  <AlertTriangle className="feature-icon" />
                  <span>Risk Identification</span>
                </div>
                <div className="feature-item">
                  <Users className="feature-icon" />
                  <span>Stakeholder Insights</span>
                </div>
                <div className="feature-item">
                  <TrendingUp className="feature-icon" />
                  <span>Workflow Analysis</span>
                </div>
              </div>

              <div className="upload-input-section">
                <input
                  type="file"
                  onChange={handleFileChange}
                  accept=".txt,.docx,.pdf"
                  className="file-input"
                  id="file-upload"
                />
                <label htmlFor="file-upload" className="file-label">
                  <FileText className="w-5 h-5" />
                  {file ? file.name : 'Choose a file (PDF, DOCX, TXT)'}
                </label>

                <button
                  onClick={handleUpload}
                  disabled={!file}
                  className="analyze-button"
                >
                  <Zap className="w-5 h-5" />
                  Analyze with Nova AI
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="loading-container">
            <div className="loading-card">
              <Loader2 className="loading-spinner" />
              <h3 className="loading-title">Analyzing with Amazon Nova...</h3>
              <div className="loading-steps">
                {[
                  'Extracting text from document',
                  'Analyzing action items with Nova Pro',
                  'Generating workflow diagram',
                  'Identifying risks and blockers',
                  'Creating stakeholder summaries'
                ].map((step, index) => (
                  <div key={index} className={`loading-step ${loadingStep === index ? 'active' : ''}`}>
                    {loadingStep > index ? (
                      <div className="step-icon">✓</div>
                    ) : loadingStep === index ? (
                      <Loader2 className="step-spinner" />
                    ) : (
                      <div className="step-icon">○</div>
                    )}
                    <span>{step}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Results Section */}
        {result && !loading && (
          <div className="results-container">
            {/* Document Header */}
            <div className="document-header">
              <div className="document-info">
                <FileText className="document-icon" />
                <div>
                  <h2 className="document-title">{result.document_name}</h2>
                  <p className="document-id">ID: {result.document_id}</p>
                </div>
              </div>
              <button onClick={() => { setResult(null); setFile(null) }} className="new-upload-btn">
                <Upload className="w-4 h-4" />
                New Analysis
              </button>
            </div>

            {/* Navigation Tabs */}
            <div className="tabs-container">
              {[
                { id: 'overview', label: 'Overview', icon: BarChart3 },
                { id: 'actions', label: 'Action Items', icon: CheckCircle2, count: result.action_items.length },
                { id: 'risks', label: 'Risks', icon: AlertTriangle, count: result.risks.length },
                { id: 'summaries', label: 'Summaries', icon: Users, count: result.summaries.length },
                { id: 'chat', label: 'Chat', icon: MessageSquare }
              ].map((tab) => {
                const Icon = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
                  >
                    <Icon className="tab-icon" />
                    <span>{tab.label}</span>
                    {tab.count !== undefined && <span className="tab-badge">{tab.count}</span>}
                  </button>
                )
              })}
            </div>

            {/* Tab Content */}
            <div className="tab-content">
              {/* Overview Tab */}
              {activeTab === 'overview' && (
                <div className="overview-content">
                  <h3 className="content-title">
                    <BarChart3 className="w-6 h-6" />
                    Analysis Overview
                  </h3>

                  {/* Key Metrics */}
                  <div className="metrics-grid">
                    <div className="metric-card blue">
                      <div className="metric-icon">
                        <CheckCircle2 className="w-8 h-8" />
                      </div>
                      <div className="metric-content">
                        <div className="metric-value">{result.action_items.length}</div>
                        <div className="metric-label">Total Actions</div>
                        <div className="metric-detail">{getStats()?.highPriority} high priority</div>
                      </div>
                    </div>

                    <div className="metric-card red">
                      <div className="metric-icon">
                        <AlertTriangle className="w-8 h-8" />
                      </div>
                      <div className="metric-content">
                        <div className="metric-value">{result.risks.length}</div>
                        <div className="metric-label">Identified Risks</div>
                        <div className="metric-detail">{getStats()?.highRisks} high severity</div>
                      </div>
                    </div>

                    <div className="metric-card green">
                      <div className="metric-icon">
                        <Users className="w-8 h-8" />
                      </div>
                      <div className="metric-content">
                        <div className="metric-value">{getStats()?.uniqueOwners}</div>
                        <div className="metric-label">Team Members</div>
                        <div className="metric-detail">{result.summaries.length} summaries generated</div>
                      </div>
                    </div>
                  </div>

                  {/* Priority Distribution */}
                  <div className="distribution-section">
                    <h4 className="section-subtitle">Priority Distribution</h4>
                    <div className="priority-bars">
                      {['high', 'medium', 'low'].map((priority) => {
                        const count = result.action_items.filter(item => item.priority.toLowerCase() === priority).length
                        const percentage = (count / result.action_items.length) * 100
                        return (
                          <div key={priority} className="priority-bar-item">
                            <div className="priority-bar-label">
                              <span className={`priority-dot ${priority}`}></span>
                              <span className="capitalize">{priority} Priority</span>
                              <span className="priority-count">{count}</span>
                            </div>
                            <div className="priority-bar-track">
                              <div
                                className={`priority-bar-fill ${priority}`}
                                style={{ width: `${percentage}%` }}
                              ></div>
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>

                  {/* Quick Actions */}
                  <div className="quick-actions-section">
                    <h4 className="section-subtitle">Quick Actions</h4>
                    <div className="quick-actions-grid">
                      {result.action_items.slice(0, 3).map((item) => (
                        <div key={item.id} className="quick-action-card">
                          <div className="quick-action-header">
                            <span className={`priority-badge ${getPriorityColor(item.priority)}`}>
                              {item.priority}
                            </span>
                            <Calendar className="w-4 h-4 text-gray-400" />
                          </div>
                          <p className="quick-action-text">{item.description}</p>
                          <div className="quick-action-footer">
                            <span className="owner-badge">{item.owner}</span>
                            <span className="deadline-text">{item.deadline}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* Actions Tab */}
              {activeTab === 'actions' && (
                <div className="actions-content">
                  <h3 className="content-title">
                    <CheckCircle2 className="w-6 h-6" />
                    Action Items
                  </h3>

                  <div className="actions-list">
                    {result.action_items.map((item) => (
                      <div key={item.id} className="action-card">
                        <div className="action-header">
                          <div className="action-id-section">
                            {getPriorityIcon(item.priority)}
                            <span className="action-id">{item.id}</span>
                            <span className={`priority-badge ${getPriorityColor(item.priority)}`}>
                              {item.priority}
                            </span>
                          </div>
                          <div className="action-status">
                            <div className={`status-dot ${item.status}`}></div>
                            <span className="capitalize">{item.status}</span>
                          </div>
                        </div>

                        <h4 className="action-title">{item.description}</h4>

                        <div className="action-details">
                          <div className="detail-item">
                            <Users className="detail-icon" />
                            <div>
                              <div className="detail-label">Owner</div>
                              <div className="detail-value">{item.owner}</div>
                            </div>
                          </div>

                          <div className="detail-item">
                            <Calendar className="detail-icon" />
                            <div>
                              <div className="detail-label">Deadline</div>
                              <div className="detail-value">{item.deadline}</div>
                            </div>
                          </div>

                          <div className="detail-item">
                            <Target className="detail-icon" />
                            <div>
                              <div className="detail-label">Priority</div>
                              <div className="detail-value capitalize">{item.priority}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Risks Tab */}
              {activeTab === 'risks' && (
                <div className="risks-content">
                  <h3 className="content-title">
                    <AlertTriangle className="w-6 h-6" />
                    Risks & Blockers
                  </h3>

                  <div className="risks-list">
                    {result.risks.map((risk) => (
                      <div key={risk.id} className={`risk-card ${getSeverityBadge(risk.severity)}`}>
                        <div className="risk-header">
                          <div className="risk-icon-section">
                            <Shield className="risk-icon" />
                            <span className="risk-id">{risk.id}</span>
                          </div>
                          <span className={`severity-badge ${getSeverityBadge(risk.severity)}`}>
                            {risk.severity} Severity
                          </span>
                        </div>

                        <h4 className="risk-title">{risk.description}</h4>

                        <div className="risk-section">
                          <div className="risk-section-label">
                            <AlertTriangle className="w-4 h-4" />
                            Impact
                          </div>
                          <p className="risk-section-content">{risk.impact}</p>
                        </div>

                        <div className="risk-section">
                          <div className="risk-section-label">
                            <CheckCircle2 className="w-4 h-4" />
                            Mitigation
                          </div>
                          <p className="risk-section-content">{risk.mitigation}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Summaries Tab */}
              {activeTab === 'summaries' && (
                <div className="summaries-content">
                  <h3 className="content-title">
                    <Users className="w-6 h-6" />
                    Stakeholder Summaries
                  </h3>

                  <div className="summaries-grid">
                    {result.summaries.map((summary, idx) => (
                      <div key={idx} className="summary-card">
                        <div className="summary-header">
                          <div className="summary-avatar">
                            {summary.stakeholder_name.charAt(0)}
                          </div>
                          <div className="summary-info">
                            <h4 className="summary-name">{summary.stakeholder_name}</h4>
                            <p className="summary-role">{summary.role}</p>
                          </div>
                          <div className="summary-badge">
                            <Award className="w-4 h-4" />
                            <span>{summary.action_count}</span>
                          </div>
                        </div>

                        <div className="summary-body">
                          <p className="summary-text">{summary.summary}</p>

                          <div className="summary-points">
                            <div className="points-label">Key Points:</div>
                            <ul className="points-list">
                              {summary.key_points.slice(0, 3).map((point, i) => (
                                <li key={i} className="point-item">
                                  <CheckCircle2 className="point-icon" />
                                  <span>{point}</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Chat Tab */}
              {activeTab === 'chat' && (
                <div className="chat-content">
                  <div className="chat-header">
                    <div className="chat-title-section">
                      <MessageSquare className="w-6 h-6" />
                      <h3 className="content-title" style={{ marginBottom: 0, paddingBottom: 0, borderBottom: 'none' }}>
                        Chat with Document
                      </h3>
                    </div>
                    <div className="model-selector">
                      <Sparkles className="w-4 h-4" />
                      <select
                        value={selectedModel}
                        onChange={(e) => setSelectedModel(e.target.value)}
                        className="model-dropdown"
                      >
                        <option value="pro">Nova Pro (Best)</option>
                        <option value="lite">Nova Lite (Fast)</option>
                        <option value="micro">Nova Micro (Fastest)</option>
                      </select>
                    </div>
                  </div>

                  <div className="chat-messages">
                    {chatMessages.length === 0 && (
                      <div className="chat-empty">
                        <MessageSquare className="empty-icon" />
                        <h4>Ask questions about your document</h4>
                        <p>Try asking: "What are the main action items?" or "Who is responsible for the API integration?"</p>
                      </div>
                    )}

                    {chatMessages.map((msg, idx) => (
                      <div key={idx} className={`chat-message ${msg.role}`}>
                        <div className="message-content">
                          <div className="message-text">{msg.content || 'No response'}</div>
                          {msg.sources && Array.isArray(msg.sources) && msg.sources.length > 0 && (
                            <div className="message-sources">
                              <div className="sources-label">📚 Sources:</div>
                              {msg.sources.slice(0, 3).map((source, i) => (
                                <div key={i} className="source-item">
                                  {typeof source === 'string' ? source : JSON.stringify(source).substring(0, 100)}
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    ))}

                    {chatLoading && (
                      <div className="chat-message assistant">
                        <div className="message-content">
                          <Loader2 className="chat-spinner" />
                          <span className="typing-indicator">Thinking...</span>
                        </div>
                      </div>
                    )}
                  </div>

                  <div className="chat-input-container">
                    <input
                      type="text"
                      value={chatInput}
                      onChange={(e) => setChatInput(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && !chatLoading && handleChat()}
                      placeholder="Ask anything about this document..."
                      className="chat-input"
                      disabled={chatLoading}
                    />
                    <button
                      onClick={handleChat}
                      disabled={!chatInput.trim() || chatLoading}
                      className="chat-send-button"
                    >
                      <Send className="w-5 h-5" />
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <p>Built for Amazon Nova Hackathon 2026</p>
          <div className="footer-badges">
            <span className="footer-badge">Amazon Nova Pro</span>
            <span className="footer-badge">Amazon Nova Lite</span>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
