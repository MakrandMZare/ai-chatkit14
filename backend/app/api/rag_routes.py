# backend/app/api/rag_routes.py
import os
import tempfile
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from typing import List
from pydantic import BaseModel

# Import the rag_manager
from ai.rag.rag_manager import rag_manager
from langchain.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Create router
rag_router = APIRouter(prefix="/rag", tags=["rag"])

class CollectionInfo(BaseModel):
    name: str
    count: int

@rag_router.get("/collections", response_model=List[CollectionInfo])
async def list_collections():
    """List all RAG collections"""
    try:
        collections = rag_manager.list_collections()
        result = []
        
        for collection_name in collections:
            collection = rag_manager.client.get_collection(collection_name)
            count = collection.count()
            result.append(CollectionInfo(name=collection_name, count=count))
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing collections: {str(e)}")

async def process_uploaded_file(tmp_path: str, collection_name: str, chunk_size: int, chunk_overlap: int, suffix: str):
    """Process uploaded file in the background"""
    try:
        # Load document based on file type
        if suffix.lower() == '.pdf':
            loader = PyPDFLoader(tmp_path)
        else:
            loader = TextLoader(tmp_path)
        
        documents = loader.load()
        
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        split_docs = text_splitter.split_documents(documents)
        
        # Add documents to collection
        rag_manager.add_documents(collection_name, split_docs)
        
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
            
    except Exception as e:
        # Log the error
        print(f"Error processing file: {str(e)}")
        # Ensure we clean up the temp file even if there's an error
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@rag_router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    collection_name: str = Form(...),
    chunk_size: int = Form(500),
    chunk_overlap: int = Form(50)
):
    """Upload a document to a RAG collection"""
    try:
        # Save uploaded file temporarily
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        # Process the file in the background
        background_tasks.add_task(
            process_uploaded_file, 
            tmp_path, 
            collection_name, 
            chunk_size, 
            chunk_overlap,
            suffix
        )
        
        return {
            "status": "success",
            "message": f"Document '{file.filename}' is being processed and will be added to collection '{collection_name}'",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@rag_router.delete("/collections/{collection_name}")
async def delete_collection(collection_name: str):
    """Delete a RAG collection"""
    try:
        rag_manager.delete_collection(collection_name)
        return {"status": "success", "message": f"Collection '{collection_name}' deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@rag_router.get("/search")
async def search_collection(collection_name: str, query: str, k: int = 5):
    """Search a collection"""
    try:
        results = rag_manager.query_collection(collection_name, query, k=k)
        formatted_results = []
        
        for i, doc in enumerate(results):
            formatted_results.append({
                "index": i,
                "content": doc.page_content,
                "metadata": doc.metadata
            })
        
        return {
            "status": "success",
            "query": query,
            "collection": collection_name,
            "results": formatted_results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
