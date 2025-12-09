"""
Vector DB MCP Tool Server

This MCP tool server handles embeddings and semantic search operations.
"""

import json
import os
from typing import Optional, List
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class VectorDBMCPTool:
    """Vector database operations using OpenAI embeddings."""

    def __init__(self):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))
        self.embedding_model = "text-embedding-3-small"
        # In-memory vector store (can be replaced with Pinecone, Weaviate, etc.)
        self.vectors = {}
        self.metadata = {}

    def create_embedding(self, text: str, doc_id: str = "") -> dict:
        """Create embeddings for text."""
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
            
            embedding = response.data[0].embedding
            
            if doc_id:
                self.vectors[doc_id] = embedding
                self.metadata[doc_id] = {"text": text[:500], "full_text_length": len(text)}
            
            return {
                "success": True,
                "doc_id": doc_id,
                "embedding_dim": len(embedding),
                "message": f"Embedding created for {doc_id}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_embeddings_batch(self, texts: List[str]) -> dict:
        """Create embeddings for multiple texts."""
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.embedding_model
            )
            
            embeddings = [item.embedding for item in response.data]
            
            # Store in vector store
            for i, embedding in enumerate(embeddings):
                doc_id = f"doc_{i}"
                self.vectors[doc_id] = embedding
                self.metadata[doc_id] = {"text": texts[i][:500], "index": i}
            
            return {
                "success": True,
                "count": len(embeddings),
                "embedding_dim": len(embeddings[0]) if embeddings else 0,
                "message": f"Created {len(embeddings)} embeddings"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def semantic_search(self, query: str, top_k: int = 5) -> dict:
        """Perform semantic search using embeddings."""
        try:
            # Get query embedding
            query_response = self.client.embeddings.create(
                input=query,
                model=self.embedding_model
            )
            query_embedding = query_response.data[0].embedding
            
            # Compute cosine similarity
            import numpy as np
            scores = {}
            
            for doc_id, vector in self.vectors.items():
                # Cosine similarity
                dot_product = np.dot(query_embedding, vector)
                norm_query = np.linalg.norm(query_embedding)
                norm_doc = np.linalg.norm(vector)
                
                if norm_query > 0 and norm_doc > 0:
                    similarity = dot_product / (norm_query * norm_doc)
                    scores[doc_id] = similarity
            
            # Get top-k results
            sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
            
            results = []
            for doc_id, score in sorted_results:
                results.append({
                    "doc_id": doc_id,
                    "similarity_score": float(score),
                    "metadata": self.metadata.get(doc_id, {})
                })
            
            return {
                "success": True,
                "query": query,
                "results": results,
                "count": len(results)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def store_vector(self, doc_id: str, embedding: List[float], metadata: dict = None) -> dict:
        """Store a vector with metadata."""
        try:
            self.vectors[doc_id] = embedding
            self.metadata[doc_id] = metadata or {}
            
            return {
                "success": True,
                "doc_id": doc_id,
                "message": f"Vector stored for {doc_id}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_vector_stats(self) -> dict:
        """Get statistics about the vector store."""
        return {
            "total_vectors": len(self.vectors),
            "embedding_dim": len(self.vectors[list(self.vectors.keys())[0]]) if self.vectors else 0,
            "status": "active"
        }

    def delete_vector(self, doc_id: str) -> dict:
        """Delete a vector from the store."""
        try:
            if doc_id in self.vectors:
                del self.vectors[doc_id]
                if doc_id in self.metadata:
                    del self.metadata[doc_id]
                return {
                    "success": True,
                    "message": f"Vector {doc_id} deleted"
                }
            else:
                return {
                    "success": False,
                    "error": f"Vector {doc_id} not found"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global tool instance
vectordb_tool = VectorDBMCPTool()


def vectordb_create_embedding(text: str, doc_id: str = "") -> str:
    """Tool function to create embedding."""
    result = vectordb_tool.create_embedding(text, doc_id)
    return json.dumps(result)


def vectordb_semantic_search(query: str, top_k: int = 5) -> str:
    """Tool function to perform semantic search."""
    result = vectordb_tool.semantic_search(query, top_k)
    return json.dumps(result, default=str)


def vectordb_get_stats() -> str:
    """Tool function to get vector store stats."""
    result = vectordb_tool.get_vector_stats()
    return json.dumps(result)


def vectordb_delete_vector(doc_id: str) -> str:
    """Tool function to delete vector."""
    result = vectordb_tool.delete_vector(doc_id)
    return json.dumps(result)
