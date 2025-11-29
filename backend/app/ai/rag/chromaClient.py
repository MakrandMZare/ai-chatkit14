# backend/app/ai/rag/chromaClient.py
import os
import chromadb
from chromadb.config import Settings
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from core.config import settings

# Ensure directory exists
os.makedirs(settings.CHROMA_PATH, exist_ok=True)

# Create the ChromaDB client
client = chromadb.PersistentClient(
    path=settings.CHROMA_PATH,
    settings=Settings(anonymized_telemetry=False)
)

# Create embeddings model
embeddings = OllamaEmbeddings(
    model=settings.EMBEDDING_MODEL,
)

# Create vector store
hand_book_vector_store = Chroma(
    collection_name="handbook",
    persist_directory=settings.CHROMA_PATH,
    embedding_function=embeddings,
    client=client,
    create_collection_if_not_exists=True,
)
