# WorkflowLens AI 🎯

Multi-agent system powered by **Amazon Nova** that transforms meeting documents into actionable intelligence. Upload PDF/DOCX/TXT files and get instant action items, workflow diagrams, risk assessments, and stakeholder summaries.

## ✨ Features

- 📄 **Document Ingestion** - Support for PDF, DOCX, and TXT files
- 🤖 **AI-Powered Analysis** - Extract action items with Amazon Nova Pro
- 📊 **Workflow Generation** - Automatic workflow diagram creation
- ⚠️ **Risk Assessment** - Identify risks, blockers, and recommendations
- 📝 **Smart Summaries** - Generate stakeholder-specific summaries
- 💬 **RAG Chat** - Ask questions about your documents with semantic search
- ⚡ **Mock Mode** - Develop without AWS credentials

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- AWS Account with Bedrock access (or use Mock Mode)

### 1. Clone & Setup Backend

```bash
# Clone repository
git clone https://github.com/yourusername/CodeLensAI.git
cd CodeLensAI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.template .env
# Edit .env with your AWS credentials (or set MOCK_MODE=True)
```

### 2. Configure Environment

Edit `.env` file:

```bash
# AWS Configuration (skip if using Mock Mode)
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here

# Nova Model IDs
NOVA_PRO_MODEL_ID=us.amazon.nova-pro-v1:0
NOVA_LITE_MODEL_ID=us.amazon.nova-lite-v1:0
NOVA_MICRO_MODEL_ID=us.amazon.nova-micro-v1:0

# Application Settings
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_EXTENSIONS=pdf,docx,txt

# Development Mode
DEBUG=True
MOCK_MODE=False  # Set True to develop without AWS
```

### 3. Run Backend Server

```bash
# Start backend (from project root)
python -m uvicorn backend.main:app --reload
```

Backend runs on **http://localhost:8000**

### 4. Setup & Run Frontend

```bash
# Open new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs on **http://localhost:5173**

### 5. Test the API

```bash
# Health check
curl http://localhost:8000/health

# Upload and analyze document
curl -X POST http://localhost:8000/api/upload \
  -F "file=@test_meeting_notes.txt"

# Chat with document
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"document_id": "doc_id", "query": "What are the action items?"}'
```

## 🏗️ Architecture

### Multi-Agent Pipeline

The system uses 5 specialized agents coordinated by an orchestrator:

1. **Ingestion Agent** - Extracts raw text from documents (PDF/DOCX/TXT)
2. **Analysis Agent** - Extracts action items using Nova Pro with comprehensive prompting
3. **Workflow Agent** - Generates workflow diagrams (nodes/edges/relationships)
4. **Risk Agent** - Identifies risks, blockers, dependencies, and recommendations
5. **Summary Agent** - Creates stakeholder-specific summaries

**Orchestrator**:
- Runs agents in optimized sequence: Ingestion → Analysis → Parallel(Workflow, Risk, Summary)
- Steps 3-5 run in parallel using `ThreadPoolExecutor` for performance
- Caches documents for deferred RAG indexing (indexing happens on first chat, not upload)
- For large documents (>1000 words), strategically samples text (40% beginning + 40% end) for speed

### RAG System

- **Deferred Indexing**: Documents are NOT indexed on upload for speed
- **On-Demand Processing**: First chat triggers document indexing
- **Semantic Search**: Uses embeddings with cosine similarity
- **Smart Chunking**: Splits text into overlapping chunks (300 chars, 20-word overlap)
- **Action Items Storage**: Stored as special chunks with metadata

## 📁 Project Structure

```
CodeLensAI/
├── backend/
│   ├── agents/              # 5 specialized agents + orchestrator
│   │   ├── ingestion_agent.py
│   │   ├── analysis_agent.py
│   │   ├── workflow_agent.py
│   │   ├── risk_agent.py
│   │   ├── summary_agent.py
│   │   └── orchestrator.py
│   ├── services/            # Core services
│   │   ├── nova_service.py      # Amazon Nova wrapper
│   │   ├── rag_service.py       # RAG implementation
│   │   └── embeddings_service.py # Embeddings & similarity
│   ├── models/              # Pydantic schemas
│   │   └── schemas.py
│   ├── config.py            # Settings management
│   └── main.py              # FastAPI application
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main UI component
│   │   ├── App.css          # Styles
│   │   └── main.tsx         # Entry point
│   ├── public/              # Static assets
│   └── package.json
├── requirements.txt         # Python dependencies
├── .env.template            # Environment template
├── .gitignore
└── README.md
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/health` | Detailed health check |
| `POST` | `/api/upload` | Upload document (PDF/DOCX/TXT), returns complete analysis |
| `POST` | `/api/analyze-text` | Analyze raw text directly |
| `POST` | `/api/chat` | Chat with document using RAG |
| `GET` | `/api/models` | List available Nova models |

### Example: Upload Document

```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@meeting_notes.pdf" \
  -H "Accept: application/json"
```

Response:
```json
{
  "document_id": "uuid-here",
  "filename": "meeting_notes.pdf",
  "action_items": [...],
  "workflow": {...},
  "risks": {...},
  "summary": {...},
  "processing_time": 2.34
}
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Amazon Nova** - AI models via AWS Bedrock
- **Boto3** - AWS SDK
- **LangChain** - LLM framework integration
- **Pydantic** - Data validation
- **pypdf** - PDF extraction
- **python-docx** - DOCX extraction

### Frontend
- **React 19** - UI framework
- **TypeScript** - Type safety
- **Vite 8** - Build tool
- **Axios** - HTTP client
- **Lucide React** - Icons

## 🔧 Development

### Mock Mode

Develop without AWS credentials:

1. Set `MOCK_MODE=True` in `.env`
2. Nova service returns realistic mock data
3. All agents work identically in mock/real mode
4. No AWS charges incurred

### Testing

```bash
# Test Nova service connection
python test_nova.py

# Test full pipeline
python test_full_pipeline.py

# Test live Nova connection (requires AWS)
python test_nova_live.py

# Quick test
python quick_test.py
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (hot reload enabled)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

## 🚢 Deployment

### Vercel Deployment (Frontend + Backend)

1. **Push to GitHub** (this repo)

2. **Deploy to Vercel**:
   ```bash
   # Install Vercel CLI
   npm i -g vercel

   # Deploy
   vercel
   ```

3. **Configure Environment Variables** in Vercel dashboard:
   - `AWS_REGION`
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `NOVA_PRO_MODEL_ID`
   - `NOVA_LITE_MODEL_ID`
   - `NOVA_MICRO_MODEL_ID`
   - `MOCK_MODE=False`

4. **Set Build Settings**:
   - Framework Preset: `Vite`
   - Build Command: `cd frontend && npm install && npm run build`
   - Output Directory: `frontend/dist`

### AWS Setup

See [AWS_SETUP_GUIDE.md](./AWS_SETUP_GUIDE.md) for detailed instructions on:
- Creating IAM user
- Enabling Amazon Nova models in Bedrock
- Setting up permissions

## 📊 Performance

- **Parallel Execution**: Workflow, Risk, and Summary agents run simultaneously
- **Text Sampling**: Large documents (>1000 words) sampled strategically for speed
- **Deferred RAG**: Documents indexed only when first chat occurs
- **Optimized Token Limits**:
  - Analysis Agent: 3000 tokens
  - Workflow Agent: 2000 tokens
  - Risk Agent: 1500 tokens
  - Summary Agent: 2500 tokens

## 🐛 Common Issues

### Nova API Errors
- Verify models enabled in AWS Bedrock (us-east-1 region)
- Check IAM user has `AmazonBedrockFullAccess` policy
- Ensure model IDs in .env match Bedrock console
- Use mock mode for development: `MOCK_MODE=True`

### Frontend CORS Issues
- Backend CORS allows all origins in development
- Update `allow_origins` in `backend/main.py` for production

### Large Document Processing
- Default max file size: 10MB (configurable in .env)
- For very large documents, increase token limits in agent code
- Consider implementing streaming responses for long-running analyses

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with Amazon Nova** 🚀 | Powered by AWS Bedrock

**#AmazonNova**
