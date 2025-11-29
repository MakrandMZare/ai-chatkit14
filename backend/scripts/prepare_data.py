# backend/scripts/prepare_data.py
import os
import sys
import logging
# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.document_loaders import (
    PyPDFLoader,
    TextLoader,
    CSVLoader,
    DirectoryLoader
)

logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_documents(data_path):
    """
    Load documents from different file types in the given path
    """
    logger.info(f"Loading documents from {data_path}")
    documents = []
    
    if not os.path.exists(data_path):
        logger.warning(f"Directory {data_path} does not exist")
        return documents
        
    for file in os.listdir(data_path):
        file_path = os.path.join(data_path, file)
        if os.path.isfile(file_path):
            try:
                if file.endswith('.pdf'):
                    logger.info(f"Loading PDF: {file_path}")
                    loader = PyPDFLoader(file_path)
                    documents.extend(loader.load())
                elif file.endswith('.txt'):
                    logger.info(f"Loading text file: {file_path}")
                    loader = TextLoader(file_path)
                    documents.extend(loader.load())
                elif file.endswith('.csv'):
                    logger.info(f"Loading CSV file: {file_path}")
                    loader = CSVLoader(file_path)
                    documents.extend(loader.load())
            except Exception as e:
                logger.error(f"Error loading file {file_path}: {e}")
    
    logger.info(f"Loaded {len(documents)} documents")
    return documents

def split_documents(documents, chunk_size=500, chunk_overlap=50):
    """
    Split documents into chunks for better retrieval
    """
    logger.info(f"Splitting documents with chunk_size={chunk_size}, chunk_overlap={chunk_overlap}")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )
    
    split_docs = text_splitter.split_documents(documents)
    logger.info(f"Split into {len(split_docs)} chunks")
    return split_docs

if __name__ == "__main__":
    # Define path to your data
    data_path = "./resource/data"
    os.makedirs(data_path, exist_ok=True)
    
    # Load documents
    documents = load_documents(data_path)
    
    if len(documents) > 0:
        # Split documents
        split_docs = split_documents(documents)
        
        # Save split docs for later use
        output_dir = "./resource"
        os.makedirs(output_dir, exist_ok=True)
        
        import pickle
        output_file = os.path.join(output_dir, "processed_documents.pkl")
        with open(output_file, "wb") as f:
            pickle.dump(split_docs, f)
        logger.info(f"Saved processed documents to {output_file}")
    else:
        logger.warning("No documents to process")
