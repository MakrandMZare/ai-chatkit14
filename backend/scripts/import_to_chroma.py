# backend/scripts/import_to_chroma.py
import os
import sys
import pickle
import logging
# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import the dotenv to load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import the rag_manager which handles ChromaDB operations
from app.ai.rag.rag_manager import rag_manager

def import_documents(documents, collection_name="handbook"):
    """
    Import documents into ChromaDB
    """
    # Make sure the collection exists
    logger.info(f"Adding {len(documents)} documents to ChromaDB collection '{collection_name}'...")
    rag_manager.add_documents(collection_name, documents)
    logger.info("Documents successfully added to ChromaDB")

if __name__ == "__main__":
    # Load processed documents
    documents = []
    pickle_path = "./resource/processed_documents.pkl"
    
    if os.path.exists(pickle_path):
        logger.info(f"Loading processed documents from {pickle_path}")
        try:
            with open(pickle_path, "rb") as f:
                documents = pickle.load(f)
            logger.info(f"Loaded {len(documents)} processed documents")
        except Exception as e:
            logger.error(f"Error loading processed documents: {e}")
    
    if not documents:
        logger.info("No processed documents found, processing data directly")
        try:
            # If no processed documents, import directly
            from prepare_data import load_documents, split_documents
            data_path = "./resource/data"
            os.makedirs(data_path, exist_ok=True)
            documents = load_documents(data_path)
            if documents:
                split_docs = split_documents(documents)
                documents = split_docs
        except Exception as e:
            logger.error(f"Error processing documents: {e}")
    
    if documents:
        # Import to ChromaDB
        import_documents(documents)
        
        # Test query
        logger.info("\nTesting a sample query...")
        try:
            results = rag_manager.query_collection("handbook", "vacation policy", k=2)
            logger.info(f"\nResults for 'vacation policy':")
            for i, doc in enumerate(results):
                logger.info(f"\nResult {i+1}:")
                logger.info(f"Content: {doc.page_content[:150]}...")
                logger.info(f"Source: {doc.metadata.get('source', 'Unknown')}")
        except Exception as e:
            logger.error(f"Error testing query: {e}")
    else:
        logger.warning("No documents to import")
