"""
RAG Service - Retrieval Augmented Generation
Enables chat with documents using embeddings and Nova models
"""

from typing import List, Dict, Any
from backend.services.embeddings_service import embeddings_service
from backend.services.nova_service import nova_service


class RAGService:
    """
    Retrieval Augmented Generation service.
    Allows users to chat with documents using semantic search.
    """

    def __init__(self):
        self.embeddings = embeddings_service
        self.nova = nova_service
        self.document_chunks: Dict[str, List[Dict[str, Any]]] = {}

    def index_document(
        self,
        document_id: str,
        text: str,
        action_items: List[Dict[str, Any]] = None,
        chunk_size: int = 300  # Reduced for speed
    ):
        """
        Index a document by creating embeddings for text chunks.

        Args:
            document_id: Unique document identifier
            text: Full document text
            action_items: Extracted action items (optional)
            chunk_size: Size of text chunks in characters
        """
        # Split text into chunks
        chunks = self._split_text(text, chunk_size)

        # Add action items as special chunks
        if action_items:
            for item in action_items:
                chunk_text = f"Action Item {item['id']}: {item['description']}. Owner: {item['owner']}. Deadline: {item['deadline']}. Priority: {item['priority']}."
                chunks.append({
                    "text": chunk_text,
                    "type": "action_item",
                    "metadata": item
                })

        # Generate embeddings for all chunks
        chunk_texts = [chunk["text"] if isinstance(chunk, dict) else chunk for chunk in chunks]
        embeddings = self.embeddings.generate_embeddings_batch(chunk_texts)

        # Store chunks with embeddings
        self.document_chunks[document_id] = []
        for i, chunk in enumerate(chunks):
            if isinstance(chunk, dict):
                chunk_data = chunk
                chunk_data["embedding"] = embeddings[i]
            else:
                chunk_data = {
                    "text": chunk,
                    "type": "text",
                    "embedding": embeddings[i],
                    "metadata": {}
                }
            self.document_chunks[document_id].append(chunk_data)

        print(f"✅ Indexed {len(chunks)} chunks for document {document_id}")

    def _split_text(self, text: str, chunk_size: int = 300) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        words = text.split()
        current_chunk = []
        current_size = 0

        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1

            if current_size >= chunk_size:
                chunks.append(" ".join(current_chunk))
                # Overlap: keep last 20 words (reduced for speed)
                current_chunk = current_chunk[-20:]
                current_size = sum(len(w) + 1 for w in current_chunk)

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def query(
        self,
        document_id: str,
        query: str,
        model_type: str = "pro",
        top_k: int = 3,
        orchestrator=None
    ) -> Dict[str, Any]:
        """
        Query a document using RAG.

        Args:
            document_id: Document to query
            query: User's question
            model_type: Nova model to use (pro, lite, micro)
            top_k: Number of relevant chunks to retrieve
            orchestrator: Optional orchestrator for deferred indexing

        Returns:
            Dictionary with answer and sources
        """
        # Check if document needs indexing (deferred indexing for speed)
        if document_id not in self.document_chunks:
            if orchestrator and document_id in orchestrator.document_cache:
                print(f"🔍 First chat - indexing document {document_id}...")
                cached = orchestrator.document_cache[document_id]
                self.index_document(
                    document_id=document_id,
                    text=cached['text'],
                    action_items=cached['action_items']
                )
                print(f"✅ Document indexed for chat")
            else:
                return {
                    "answer": "Document not found. Please upload a document first.",
                    "sources": [],
                    "success": False
                }

        # Generate query embedding
        query_embedding = self.embeddings.generate_embedding(query)

        # Get document chunks
        chunks = self.document_chunks[document_id]
        chunk_embeddings = [chunk["embedding"] for chunk in chunks]

        # Find most relevant chunks
        similar_chunks = self.embeddings.find_most_similar(
            query_embedding,
            chunk_embeddings,
            top_k=top_k
        )

        # Retrieve relevant context
        context_parts = []
        sources = []

        for result in similar_chunks:
            chunk = chunks[result["index"]]
            context_parts.append(chunk["text"])
            # Simplified source format for frontend
            source_text = chunk["text"][:150] + "..." if len(chunk["text"]) > 150 else chunk["text"]
            sources.append(source_text)

        context = "\n\n".join(context_parts)

        # Build prompt for Nova
        prompt = f"""You are a helpful assistant analyzing a meeting document. Answer the user's question based on the provided context.

Context from document:
{context}

User Question: {query}

Provide a clear, concise answer based on the context. If the answer is not in the context, say so."""

        # Generate answer using Nova
        response = self.nova.invoke_nova(
            prompt=prompt,
            model_type=model_type,
            max_tokens=500,
            temperature=0.7
        )

        return {
            "answer": response["content"],
            "sources": sources,
            "model_used": response.get("model"),
            "success": True
        }

    def get_smart_recommendations(
        self,
        document_id: str,
        action_items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate smart recommendations based on semantic similarity.

        Args:
            document_id: Document ID
            action_items: List of action items

        Returns:
            List of recommendations
        """
        recommendations = []

        if document_id not in self.document_chunks:
            return recommendations

        # Find similar action items (potential dependencies)
        action_chunks = [
            chunk for chunk in self.document_chunks[document_id]
            if chunk["type"] == "action_item"
        ]

        for i, item1 in enumerate(action_items):
            item1_text = f"{item1['description']} {item1['owner']}"
            item1_embedding = self.embeddings.generate_embedding(item1_text)

            # Find similar actions
            similar_actions = []
            for j, chunk in enumerate(action_chunks):
                if i != j:
                    similarity = self.embeddings.cosine_similarity(
                        item1_embedding,
                        chunk["embedding"]
                    )
                    if similarity > 0.7:  # High similarity threshold
                        similar_actions.append({
                            "action": chunk["metadata"],
                            "similarity": similarity
                        })

            if similar_actions:
                recommendations.append({
                    "action_id": item1["id"],
                    "recommendation": f"This action is similar to {len(similar_actions)} other action(s). Consider grouping or coordinating.",
                    "related_actions": [a["action"]["id"] for a in similar_actions]
                })

        return recommendations


# Singleton instance
rag_service = RAGService()
