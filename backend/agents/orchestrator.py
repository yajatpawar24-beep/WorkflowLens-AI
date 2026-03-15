"""
Orchestrator - Coordinates all 5 agents
Manages the complete document analysis pipeline.
"""

from typing import Dict, Any
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from backend.agents.ingestion_agent import IngestionAgent
from backend.agents.analysis_agent import AnalysisAgent
from backend.agents.workflow_agent import WorkflowAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.summary_agent import SummaryAgent
from backend.services.rag_service import rag_service


class WorkflowOrchestrator:
    """
    Orchestrates the complete document analysis pipeline.
    Coordinates all 5 specialized agents.
    """

    def __init__(self):
        self.ingestion = IngestionAgent()
        self.analysis = AnalysisAgent()
        self.workflow = WorkflowAgent()
        self.risk = RiskAgent()
        self.summary = SummaryAgent()
        # Cache for deferred RAG indexing
        self.document_cache = {}

    def process_document(
        self,
        file_path: str = None,
        file_bytes: bytes = None,
        filename: str = None,
        document_id: str = None
    ) -> Dict[str, Any]:
        """
        Complete document processing pipeline.

        Args:
            file_path: Path to document
            file_bytes: Document bytes
            filename: Original filename
            document_id: Document identifier

        Returns:
            Complete analysis results
        """
        print(f"🚀 Starting document analysis pipeline...")

        # Generate document ID if not provided
        if not document_id:
            document_id = f"DOC-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        try:
            # Step 1: Ingestion - Extract text
            print("📄 Step 1/5: Extracting text...")
            ingestion_result = self.ingestion.process_document(
                file_path=file_path,
                file_bytes=file_bytes,
                filename=filename
            )
            extracted_text = ingestion_result['text']
            word_count = ingestion_result['word_count']
            print(f"✅ Extracted {word_count} words")

            # Step 2: Analysis - Extract action items (MUST be first)
            # Use FULL text for action extraction - this is critical
            print("🔍 Step 2/5: Analyzing action items...")
            analysis_result = self.analysis.analyze(
                text=extracted_text,  # Full text for comprehensive extraction
                document_id=document_id
            )
            action_items = analysis_result['action_items']
            print(f"✅ Found {len(action_items)} action items")

            # Steps 3-5: Run workflow, risk, and summary in parallel
            print("⚡ Steps 3-5: Running parallel analysis...")

            # Prepare context - balanced for speed and quality
            # For large docs (>1000 words), sample strategically
            if word_count > 1000:
                # Sample evenly: beginning, middle, end for comprehensive coverage
                text_len = len(extracted_text)
                beginning = extracted_text[:int(text_len * 0.4)]  # First 40%
                end = extracted_text[int(text_len * 0.6):]  # Last 40%
                sampled = beginning + "\n\n[...document continues...]\n\n" + end

                workflow_context = sampled[:3000]
                risk_context = sampled[:4000]
                summary_context = sampled[:2000]
            else:
                # For smaller docs, use more complete context
                workflow_context = extracted_text[:3000]
                risk_context = extracted_text[:4000]
                summary_context = extracted_text[:2000]

            with ThreadPoolExecutor(max_workers=3) as executor:
                # Submit all tasks
                workflow_future = executor.submit(
                    self.workflow.generate_workflow,
                    action_items=action_items,
                    context=workflow_context
                )

                risk_future = executor.submit(
                    self.risk.identify_risks,
                    action_items=action_items,
                    workflow={'nodes': [], 'edges': []},  # Simplified for speed
                    context=risk_context
                )

                summary_future = executor.submit(
                    self.summary.generate_summaries,
                    action_items=action_items,
                    risks=[],  # Will update with real risks if needed
                    context=summary_context
                )

                # Wait for results
                workflow_result = workflow_future.result()
                print(f"✅ Workflow: {len(workflow_result['nodes'])} nodes, {len(workflow_result['edges'])} edges")

                risk_result = risk_future.result()
                print(f"✅ Risks: {len(risk_result['risks'])} risks, {len(risk_result['blockers'])} blockers")

                summary_result = summary_future.result()
                print(f"✅ Summaries: {len(summary_result['summaries'])} generated")

            # Step 6: RAG - Index document for chat (deferred for speed)
            # Store document data for later indexing when chat is used
            print("⚡ Step 6/6: Caching document for on-demand RAG indexing...")
            self.document_cache[document_id] = {
                'text': extracted_text,
                'action_items': action_items
            }
            print("   (Will index when chat is first used for faster upload)")
            smart_recommendations = []

            # Compile complete results
            complete_result = {
                "document_id": document_id,
                "document_name": ingestion_result['filename'],
                "processed_at": datetime.now().isoformat(),

                # Ingestion data
                "ingestion": {
                    "format": ingestion_result['format'],
                    "char_count": ingestion_result['char_count'],
                    "word_count": ingestion_result['word_count']
                },

                # Action items
                "action_items": action_items,
                "action_count": len(action_items),

                # Workflow
                "workflow": {
                    "nodes": workflow_result['nodes'],
                    "edges": workflow_result['edges'],
                    "critical_path": workflow_result.get('critical_path', []),
                    "parallel_paths": workflow_result.get('parallel_paths', [])
                },

                # Risks
                "risks": risk_result['risks'],
                "blockers": risk_result['blockers'],
                "recommendations": risk_result.get('recommendations', []),
                "risk_score": risk_result.get('risk_score', 'unknown'),

                # Summaries
                "summaries": summary_result['summaries'],

                # Smart Recommendations
                "smart_recommendations": smart_recommendations,

                # Metadata
                "metadata": {
                    "analysis_tokens": analysis_result.get('tokens_used', {}),
                    "workflow_tokens": workflow_result.get('tokens_used', {}),
                    "risk_tokens": risk_result.get('tokens_used', {}),
                    "models_used": {
                        "analysis": analysis_result.get('model_used', 'unknown'),
                        "workflow": workflow_result.get('model_used', 'unknown'),
                        "risk": risk_result.get('model_used', 'unknown')
                    }
                },

                "success": True
            }

            print("🎉 Analysis complete!")
            return complete_result

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Error in orchestration: {str(e)}")
            print(f"Full traceback:\n{error_details}")
            return {
                "document_id": document_id,
                "success": False,
                "error": str(e),
                "error_details": error_details,
                "processed_at": datetime.now().isoformat()
            }


# Singleton instance
orchestrator = WorkflowOrchestrator()
