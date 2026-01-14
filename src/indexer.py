"""
Standard Azure AI Search indexer without vector embeddings
"""

import logging
import requests
from typing import List, Dict, Optional
from pathlib import Path
from config import Config
from src.extractors import ExtractorFactory

logger = logging.getLogger(__name__)
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))


class Indexer:
    """Index documents in Azure AI Search (text search only)"""
    
    def __init__(self, config: Config = None):
        self.config = config or Config
        self.config.validate()
        self.search_endpoint = self.config.AZURE_SEARCH_ENDPOINT
        self.search_key = self.config.AZURE_SEARCH_KEY
        self.index_name = self.config.AZURE_SEARCH_INDEX_NAME
        self.api_version = "2023-11-01"
    
    def _get_headers(self) -> Dict[str, str]:
        """Get authorization headers"""
        return {
            "Content-Type": "application/json",
            "api-key": self.search_key
        }
    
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
    
    def index_documents(self, file_paths: List[str], batch_size: int = None) -> bool:
        """Index documents from file paths"""
        batch_size = batch_size or self.config.BATCH_SIZE
        documents = []
        
        logger.info(f"Processing {len(file_paths)} files...")
        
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
                
                for chunk_idx, chunk in enumerate(chunks):
                    doc = {
                        "id": f"{Path(file_path).stem}_{chunk_idx}",
                        "content": chunk,
                        "title": metadata.get("fileName", ""),
                        "filePath": metadata.get("filePath", ""),
                        "fileType": metadata.get("fileType", ""),
                        "size": metadata.get("fileSize", 0),
                        "createdDateTime": metadata.get("createdDateTime", ""),
                        "modifiedDateTime": metadata.get("modifiedDateTime", ""),
                        "chunkNumber": chunk_idx,
                        "totalChunks": len(chunks)
                    }
                    documents.append(doc)
                
                logger.info(f"Extracted {len(chunks)} chunks from {Path(file_path).name}")
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                continue
        
        if not documents:
            logger.warning("No documents to index")
            return False
        
        # Upload in batches
        return self._upload_documents(documents, batch_size)
    
    def _upload_documents(self, documents: List[Dict], batch_size: int) -> bool:
        """Upload documents to search index in batches"""
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs/search.index?api-version={self.api_version}"
        
        success_count = 0
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            
            payload = {
                "value": [{"@search.action": "upload", **doc} for doc in batch]
            }
            
            try:
                response = requests.post(url, json=payload, headers=self._get_headers())
                
                if response.status_code in [200, 201]:
                    success_count += len(batch)
                    logger.info(f"Successfully indexed batch {i // batch_size + 1} ({len(batch)} docs)")
                else:
                    logger.error(f"Upload failed: {response.status_code} - {response.text}")
            
            except Exception as e:
                logger.error(f"Error uploading batch: {e}")
        
        logger.info(f"Indexed {success_count}/{len(documents)} documents")
        return success_count > 0
    
    def index_directory(self, directory_path: str) -> bool:
        """Index all supported files in a directory"""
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
        return self.index_documents([str(f) for f in file_paths])
