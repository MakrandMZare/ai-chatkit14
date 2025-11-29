# In backend/app/ai/tools/rag_tools.py
from langchain_core.tools import BaseTool, tool
from ai.rag.rag_manager import rag_manager

@tool
async def list_knowledge_bases() -> str:
    """List all available knowledge bases"""
    collections = rag_manager.list_collections()
    if not collections:
        return "No knowledge bases found"
    return "Available knowledge bases: " + ", ".join(collections)

@tool
async def search_knowledge_base(knowledge_base: str, query: str, num_results: int = 5) -> str:
    """Search a specific knowledge base for information"""
    try:
        results = rag_manager.query_collection(knowledge_base, query, k=num_results)
        if not results:
            return f"No results found in knowledge base '{knowledge_base}' for query: {query}"
        
        formatted_results = []
        for i, doc in enumerate(results):
            source = doc.metadata.get("source", "Unknown source")
            formatted_results.append(f"Result {i+1} from {source}:\n{doc.page_content}")
        
        return "\n\n".join(formatted_results)
    except Exception as e:
        return f"Error searching knowledge base '{knowledge_base}': {str(e)}"
