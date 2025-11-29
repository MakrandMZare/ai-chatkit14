# backend/app/ai/rag/rag_manager.py
import os
from typing import List, Optional
from langchain_core.documents import Document
import chromadb
from langchain_chroma import Chroma
from core.config import settings

# Import embeddings from chromaClient to ensure consistency
from ai.rag.chromaClient import client, embeddings

class RAGManager:
    """Manager for handling multiple RAG collections"""
    
    def __init__(self):
        self.client = client
        self.embeddings = embeddings
        self.collections = {}
        
    def get_collection(self, collection_name: str) -> Chroma:
        """Get or create a collection"""
        if collection_name in self.collections:
            return self.collections[collection_name]
        
        vector_store = Chroma(
            collection_name=collection_name,
            persist_directory=settings.CHROMA_PATH,
            embedding_function=self.embeddings,
            client=self.client,
            create_collection_if_not_exists=True,
        )
        self.collections[collection_name] = vector_store
        return vector_store
    
    def query_collection(self, collection_name: str, query: str, k: int = 5) -> List[Document]:
        """Query a specific collection"""
        vector_store = self.get_collection(collection_name)
        return vector_store.similarity_search(query, k=k)
    
    def add_documents(self, collection_name: str, documents: List[Document]) -> None:
        """Add documents to a collection"""
        vector_store = self.get_collection(collection_name)
        vector_store.add_documents(documents)
    
    def list_collections(self) -> List[str]:
        """List all available collections"""
        return [collection.name for collection in self.client.list_collections()]
    
    def delete_collection(self, collection_name: str) -> None:
        """Delete a collection"""
        self.client.delete_collection(collection_name)
        if collection_name in self.collections:
            del self.collections[collection_name]

# Create a singleton instance
rag_manager = RAGManager()
