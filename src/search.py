"""
Search client for querying Azure AI Search indices
Supports both text and vector/semantic search
"""

import logging
import requests
from typing import List, Dict, Optional, Tuple
from config import Config

logger = logging.getLogger(__name__)
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))


class SearchClient:
    """Client for searching Azure AI Search indices"""
    
    def __init__(self, index_name: str = None, config: Config = None):
        self.config = config or Config
        self.config.validate()
        
        self.search_endpoint = self.config.AZURE_SEARCH_ENDPOINT
        self.search_key = self.config.AZURE_SEARCH_KEY
        self.index_name = index_name or self.config.AZURE_SEARCH_INDEX_NAME
        self.api_version = "2023-11-01"
    
    def _get_headers(self) -> Dict[str, str]:
        """Get authorization headers"""
        return {
            "Content-Type": "application/json",
            "api-key": self.search_key
        }
    
    def search(
        self,
        query: str,
        top: int = 5,
        filter_expr: Optional[str] = None,
        semantic_config: Optional[str] = None
    ) -> List[Dict]:
        """
        Search the index
        
        Args:
            query: Search query text
            top: Number of results to return
            filter_expr: Optional OData filter expression
            semantic_config: Optional semantic configuration name for reranking
        
        Returns:
            List of search results
        """
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs/search?api-version={self.api_version}"
        
        payload = {
            "search": query,
            "top": top,
            "searchMode": "any",
            "queryType": "simple"
        }
        
        if filter_expr:
            payload["filter"] = filter_expr
        
        if semantic_config:
            payload["queryType"] = "semantic"
            payload["semanticConfiguration"] = semantic_config
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers())
            
            if response.status_code == 200:
                results = response.json()
                return results.get("value", [])
            else:
                logger.error(f"Search failed: {response.status_code} - {response.text}")
                return []
        
        except Exception as e:
            logger.error(f"Error performing search: {e}")
            return []
    
    def vector_search(
        self,
        vector: List[float],
        top: int = 5,
        filter_expr: Optional[str] = None
    ) -> List[Dict]:
        """
        Perform vector similarity search
        
        Args:
            vector: Query vector embedding
            top: Number of results to return
            filter_expr: Optional OData filter expression
        
        Returns:
            List of search results with scores
        """
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs/search?api-version={self.api_version}"
        
        payload = {
            "vectors": [
                {
                    "value": vector,
                    "fields": "contentVector",
                    "k": top
                }
            ]
        }
        
        if filter_expr:
            payload["filter"] = filter_expr
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers())
            
            if response.status_code == 200:
                results = response.json()
                return results.get("value", [])
            else:
                logger.error(f"Vector search failed: {response.status_code} - {response.text}")
                return []
        
        except Exception as e:
            logger.error(f"Error performing vector search: {e}")
            return []
    
    def hybrid_search(
        self,
        query: str,
        vector: Optional[List[float]] = None,
        top: int = 5,
        filter_expr: Optional[str] = None
    ) -> List[Dict]:
        """
        Perform hybrid search combining text and vector search
        
        Args:
            query: Search query text
            vector: Optional query vector for vector search
            top: Number of results to return
            filter_expr: Optional OData filter expression
        
        Returns:
            List of search results with combined relevance scores
        """
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs/search?api-version={self.api_version}"
        
        payload = {
            "search": query,
            "top": top,
            "searchMode": "any"
        }
        
        if vector:
            payload["vectors"] = [
                {
                    "value": vector,
                    "fields": "contentVector",
                    "k": top
                }
            ]
        
        if filter_expr:
            payload["filter"] = filter_expr
        
        try:
            response = requests.post(url, json=payload, headers=self._get_headers())
            
            if response.status_code == 200:
                results = response.json()
                return results.get("value", [])
            else:
                logger.error(f"Hybrid search failed: {response.status_code} - {response.text}")
                return []
        
        except Exception as e:
            logger.error(f"Error performing hybrid search: {e}")
            return []
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Retrieve a specific document by ID"""
        url = f"{self.search_endpoint}/indexes/{self.index_name}/docs('{doc_id}')?api-version={self.api_version}"
        
        try:
            response = requests.get(url, headers=self._get_headers())
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                logger.warning(f"Document not found: {doc_id}")
                return None
            else:
                logger.error(f"Get document failed: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error retrieving document: {e}")
            return None
    
    def get_index_statistics(self) -> Optional[Dict]:
        """Get index statistics"""
        url = f"{self.search_endpoint}/indexes/{self.index_name}/stats?api-version={self.api_version}"
        
        try:
            response = requests.get(url, headers=self._get_headers())
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Get stats failed: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return None
