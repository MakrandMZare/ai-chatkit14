# backend/scripts/create_collections.py
import os
import sys
import glob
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

# Import the rag_manager
from app.ai.rag.rag_manager import rag_manager
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.document_loaders import PyPDFLoader, TextLoader

def process_documents(directory, collection_name, glob_pattern, loader_class, chunk_size=500):
    """Process documents and add them to a collection"""
    if not os.path.exists(directory):
        logger.warning(f"Directory {directory} does not exist")
        return
        
    files = glob.glob(f"{directory}/{glob_pattern}")
    if not files:
        logger.warning(f"No files matching pattern '{glob_pattern}' found in {directory}")
        return
    
    all_docs = []
    for file_path in files:
        try:
            logger.info(f"Processing {file_path}...")
            loader = loader_class(file_path)
            docs = loader.load()
            all_docs.extend(docs)
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
    
    if not all_docs:
        logger.warning(f"No documents were loaded for collection '{collection_name}'")
        return
        
    # Split documents
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, 
        chunk_overlap=50
    )
    split_docs = text_splitter.split_documents(all_docs)
    
    # Add to collection
    logger.info(f"Adding {len(split_docs)} document chunks to collection '{collection_name}'")
    rag_manager.add_documents(collection_name, split_docs)
    logger.info(f"Successfully added documents to collection '{collection_name}'")

if __name__ == "__main__":
    # Define your data organization
    data_dir = "./resource/data"
    os.makedirs(data_dir, exist_ok=True)
    
    collections = [
        {
            "name": "employee_handbook",
            "pattern": "handbook*.pdf",
            "loader": PyPDFLoader,
            "chunk_size": 300
        },
        {
            "name": "company_policies",
            "pattern": "policy*.pdf",
            "loader": PyPDFLoader,
            "chunk_size": 500
        },
        {
            "name": "technical_docs",
            "pattern": "tech/*.txt",
            "loader": TextLoader,
            "chunk_size": 1000
        }
    ]
    
    # Process each collection
    for collection in collections:
        try:
            process_documents(
                data_dir,
                collection["name"],
                collection["pattern"],
                collection["loader"],
                collection["chunk_size"]
            )
        except Exception as e:
            logger.error(f"Error processing collection {collection['name']}: {e}")
    
    # List all collections
    logger.info("\nAll collections:")
    collections = rag_manager.list_collections()
    if collections:
        for collection in collections:
            logger.info(f"- {collection}")
    else:
        logger.warning("No collections found")
