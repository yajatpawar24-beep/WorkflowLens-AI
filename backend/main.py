from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from backend.config import settings
from backend.models.schemas import UploadResponse
from backend.agents.orchestrator import orchestrator
from backend.services.rag_service import rag_service
from typing import Dict
import os
from pathlib import Path
from datetime import datetime

app = FastAPI(
    title="WorkflowLens AI",
    description="Multi-agent system for meeting document intelligence",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "WorkflowLens AI",
        "status": "running",
        "version": "1.0.0",
        "mock_mode": settings.mock_mode
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "aws_region": settings.aws_region,
        "mock_mode": settings.mock_mode,
        "models": {
            "nova_pro": settings.nova_pro_model_id,
            "nova_lite": settings.nova_lite_model_id,
            "nova_micro": settings.nova_micro_model_id
        }
    }


@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document for analysis.
    Accepts: PDF, DOCX, TXT files
    Processes immediately and returns complete results.
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    ext = file.filename.split(".")[-1].lower()
    if ext not in settings.allowed_extensions.split(","):
        raise HTTPException(
            status_code=400,
            detail=f"File type .{ext} not allowed. Allowed: {settings.allowed_extensions}"
        )

    # Generate document ID
    document_id = f"DOC-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    try:
        print(f"📥 Receiving file: {file.filename} ({ext})")

        # Read file contents
        file_bytes = await file.read()
        print(f"✅ File read successfully: {len(file_bytes)} bytes")

        # Process document through orchestrator
        print("🚀 Starting orchestrator...")
        result = orchestrator.process_document(
            file_bytes=file_bytes,
            filename=file.filename,
            document_id=document_id
        )

        if not result.get('success'):
            error_msg = result.get('error', 'Unknown error')
            error_details = result.get('error_details', '')
            print(f"❌ Processing failed: {error_msg}")
            if error_details:
                print(f"Error details:\n{error_details}")

            raise HTTPException(
                status_code=500,
                detail=f"Processing failed: {error_msg}"
            )

        print(f"✅ Processing completed successfully for {document_id}")
        return result

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"❌ Unexpected error: {str(e)}")
        print(f"Traceback:\n{error_trace}")

        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )


@app.post("/api/analyze-text")
async def analyze_text(data: Dict):
    """
    Analyze raw text directly without file upload.
    Useful for testing and quick analysis.
    """
    text = data.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="No text provided")

    document_id = f"TEXT-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    try:
        # Create a temporary text file in memory
        result = orchestrator.process_document(
            file_bytes=text.encode('utf-8'),
            filename="direct_text.txt",
            document_id=document_id
        )

        if not result.get('success'):
            raise HTTPException(
                status_code=500,
                detail=f"Processing failed: {result.get('error', 'Unknown error')}"
            )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing text: {str(e)}"
        )


@app.post("/api/chat")
async def chat_with_document(data: Dict):
    """
    Chat with a document using RAG.
    Supports model selection (pro, lite, micro).
    Indexes document on first chat if not already indexed.
    """
    document_id = data.get("document_id", "")
    query = data.get("query", "")
    model_type = data.get("model", "pro")  # Default to pro

    if not document_id:
        raise HTTPException(status_code=400, detail="No document_id provided")

    if not query:
        raise HTTPException(status_code=400, detail="No query provided")

    # Validate model type
    valid_models = ["pro", "lite", "micro"]
    if model_type not in valid_models:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model. Choose from: {', '.join(valid_models)}"
        )

    try:
        # Pass orchestrator for deferred indexing
        result = rag_service.query(
            document_id=document_id,
            query=query,
            model_type=model_type,
            top_k=2,  # Reduced for faster responses
            orchestrator=orchestrator  # For deferred indexing
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error during chat: {str(e)}"
        )


@app.get("/api/models")
async def get_available_models():
    """Get list of available Nova models"""
    return {
        "models": [
            {
                "id": "pro",
                "name": "Nova Pro",
                "description": "Most capable, best for complex analysis",
                "model_id": settings.nova_pro_model_id
            },
            {
                "id": "lite",
                "name": "Nova Lite",
                "description": "Fast and efficient, good for summaries",
                "model_id": settings.nova_lite_model_id
            },
            {
                "id": "micro",
                "name": "Nova Micro",
                "description": "Ultra-fast, great for simple queries",
                "model_id": settings.nova_micro_model_id
            }
        ]
    }


if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
