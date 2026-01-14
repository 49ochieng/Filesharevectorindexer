"""
Vector-enabled indexer with Azure OpenAI embeddings
"""

import logging
import requests
import json
from typing import List, Dict, Optional
from pathlib import Path
from config import Config
from src.extractors import ExtractorFactory
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient as AzureSearchClient
from azure.search.documents.models import Vector

logger = logging.getLogger(__name__)
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))


class VectorIndexer:
    """Index documents with vector embeddings for semantic search"""
    
    def __init__(self, config: Config = None):
        self.config = config or Config
        self.config.validate()
        self.config.validate_vector_config()
        
        self.search_endpoint = self.config.AZURE_SEARCH_ENDPOINT
        self.search_key = self.config.AZURE_SEARCH_KEY
        self.index_name = self.config.AZURE_SEARCH_VECTOR_INDEX_NAME
        self.api_version = "2023-11-01"
        
        # OpenAI for embeddings
        self.openai_endpoint = self.config.AZURE_OPENAI_ENDPOINT
        self.openai_key = self.config.AZURE_OPENAI_KEY
        self.embedding_deployment = self.config.AZURE_OPENAI_EMBEDDING_DEPLOYMENT
        self.openai_api_version = self.config.AZURE_OPENAI_API_VERSION
    
    def _get_search_headers(self) -> Dict[str, str]:
        """Get Azure Search authorization headers"""
        return {
            "Content-Type": "application/json",
            "api-key": self.search_key
        }
    
    def _get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings from Azure OpenAI"""
        url = f"{self.openai_endpoint}/openai/deployments/{self.embedding_deployment}/embeddings?api-version={self.openai_api_version}"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.openai_key
        }
        
        embeddings = []
        
        for text in texts:
            payload = {
                "input": text,
                "model": self.embedding_deployment
            }
            
            try:
                response = requests.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    embeddings.append(data["data"][0]["embedding"])
                else:
                    logger.error(f"Embedding request failed: {response.status_code}")
                    embeddings.append([0.0] * 3072)  # Default embedding size
            
            except Exception as e:
                logger.error(f"Error getting embedding: {e}")
                embeddings.append([0.0] * 3072)
        
        return embeddings
    
    def _chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """Split text into overlapping chunks"""
        chunk_size = chunk_size or self.config.CHUNK_SIZE
        overlap = overlap or self.config.CHUNK_OVERLAP
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunks.append(text[start:end])
            start = end - overlap if end < len(text) else len(text)
        
        return chunks
    
    def index_documents_with_vectors(self, file_paths: List[str], batch_size: int = None) -> bool:
        """Index documents with vector embeddings"""
        batch_size = batch_size or self.config.BATCH_SIZE
        documents = []
        
        logger.info(f"Processing {len(file_paths)} files for vector indexing...")
        
        for file_path in file_paths:
            try:
                extractor = ExtractorFactory.get_extractor(file_path)
                if not extractor:
                    logger.warning(f"Skipping {file_path} - no extractor found")
                    continue
                
                content, metadata = extractor.extract(file_path)
                
                if not content:
                    logger.warning(f"No content extracted from {file_path}")
                    continue
                
                # Create chunks
                chunks = self._chunk_text(content)
                
                # Get embeddings for all chunks
                logger.info(f"Getting embeddings for {len(chunks)} chunks from {Path(file_path).name}...")
                embeddings = self._get_embeddings(chunks)
                
                for chunk_idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                    doc = {
                        "id": f"{Path(file_path).stem}_{chunk_idx}",
                        "content": chunk,
                        "chunk": chunk,
                        "contentVector": embedding,
                        "title": metadata.get("fileName", ""),
                        "name": metadata.get("fileName", ""),
                        "filePath": metadata.get("filePath", ""),
                        "extension": Path(file_path).suffix,
                        "size": metadata.get("fileSize", 0),
                        "createdDateTime": metadata.get("createdDateTime", ""),
                        "modifiedDateTime": metadata.get("modifiedDateTime", ""),
                        "createdBy": metadata.get("author", "Unknown"),
                        "lastModifiedBy": metadata.get("author", "Unknown"),
                        "fileType": metadata.get("fileType", ""),
                        "url": f"file://{metadata.get('filePath', '')}",
                        "chunkNumber": chunk_idx,
                        "totalChunks": len(chunks)
                    }
                    documents.append(doc)
                
                logger.info(f"Created {len(chunks)} vector-enabled chunks from {Path(file_path).name}")
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                continue
        
        if not documents:
            logger.warning("No documents to index")
            return False
        
        # Upload in batches
        return self._upload_documents(documents, batch_size)
    
    def _upload_documents(self, documents: List[Dict], batch_size: int) -> bool:
        """Upload documents with vectors to search index"""
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs/search.index?api-version={self.api_version}"
        
        success_count = 0
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            
            payload = {
                "value": [{"@search.action": "upload", **doc} for doc in batch]
            }
            
            try:
                response = requests.post(url, json=payload, headers=self._get_search_headers())
                
                if response.status_code in [200, 201]:
                    success_count += len(batch)
                    logger.info(f"Successfully indexed batch {i // batch_size + 1} ({len(batch)} docs)")
                else:
                    logger.error(f"Upload failed: {response.status_code} - {response.text}")
            
            except Exception as e:
                logger.error(f"Error uploading batch: {e}")
        
        logger.info(f"Vector indexed {success_count}/{len(documents)} documents")
        return success_count > 0
    
    def index_directory_with_vectors(self, directory_path: str) -> bool:
        """Index all supported files in a directory with vector embeddings"""
        path = Path(directory_path)
        
        if not path.exists():
            logger.error(f"Directory not found: {directory_path}")
            return False
        
        # Find all supported files
        file_paths = []
        for ext in self.config.SUPPORTED_EXTENSIONS:
            file_paths.extend(path.rglob(f"*{ext}"))
        
        if not file_paths:
            logger.warning(f"No supported files found in {directory_path}")
            return False
        
        logger.info(f"Found {len(file_paths)} files to index")
        return self.index_documents_with_vectors([str(f) for f in file_paths])
