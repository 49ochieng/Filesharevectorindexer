"""
Configuration management for File Share Indexer
Loads settings from environment variables with validation
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import List, Optional

# Load environment variables from .env file
load_dotenv()

class Config:
    """Central configuration class"""
    
    # Azure AI Search
    AZURE_SEARCH_ENDPOINT: str = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    AZURE_SEARCH_KEY: str = os.getenv("AZURE_SEARCH_KEY", "")
    AZURE_SEARCH_INDEX_NAME: str = os.getenv("AZURE_SEARCH_INDEX_NAME", "fileshare-documents")
    AZURE_SEARCH_VECTOR_INDEX_NAME: str = os.getenv("AZURE_SEARCH_VECTOR_INDEX_NAME", "fileshare-vector-documents")
    
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_KEY: str = os.getenv("AZURE_OPENAI_KEY", "")
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")
    AZURE_OPENAI_CHAT_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4")
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview")
    
    # File Share
    FILE_SHARE_PATH: str = os.getenv("FILE_SHARE_PATH", "")
    SUPPORTED_EXTENSIONS: List[str] = os.getenv("SUPPORTED_EXTENSIONS", ".txt,.docx,.pdf,.xlsx,.pptx").split(",")
    
    # Indexing
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "100"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "indexer.log")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present"""
        required = [
            ("AZURE_SEARCH_ENDPOINT", cls.AZURE_SEARCH_ENDPOINT),
            ("AZURE_SEARCH_KEY", cls.AZURE_SEARCH_KEY),
        ]
        
        missing = [name for name, value in required if not value]
        
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def validate_vector_config(cls) -> bool:
        """Validate vector search configuration"""
        required = [
            ("AZURE_OPENAI_ENDPOINT", cls.AZURE_OPENAI_ENDPOINT),
            ("AZURE_OPENAI_KEY", cls.AZURE_OPENAI_KEY),
            ("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", cls.AZURE_OPENAI_EMBEDDING_DEPLOYMENT),
        ]
        
        missing = [name for name, value in required if not value]
        
        if missing:
            raise ValueError(f"Missing required vector configuration: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def print_config(cls, hide_secrets: bool = True):
        """Print current configuration (with secrets masked)"""
        print("=" * 70)
        print("CONFIGURATION")
        print("=" * 70)
        
        def mask_secret(value: str) -> str:
            if not value or not hide_secrets:
                return value
            return value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
        
        print(f"\nAzure AI Search:")
        print(f"  Endpoint: {cls.AZURE_SEARCH_ENDPOINT}")
        print(f"  Key: {mask_secret(cls.AZURE_SEARCH_KEY)}")
        print(f"  Index: {cls.AZURE_SEARCH_INDEX_NAME}")
        print(f"  Vector Index: {cls.AZURE_SEARCH_VECTOR_INDEX_NAME}")
        
        print(f"\nAzure OpenAI:")
        print(f"  Endpoint: {cls.AZURE_OPENAI_ENDPOINT}")
        print(f"  Key: {mask_secret(cls.AZURE_OPENAI_KEY)}")
        print(f"  Embedding Model: {cls.AZURE_OPENAI_EMBEDDING_DEPLOYMENT}")
        print(f"  Chat Model: {cls.AZURE_OPENAI_CHAT_DEPLOYMENT}")
        
        print(f"\nFile Share:")
        print(f"  Path: {cls.FILE_SHARE_PATH}")
        print(f"  Extensions: {', '.join(cls.SUPPORTED_EXTENSIONS)}")
        
        print(f"\nIndexing:")
        print(f"  Chunk Size: {cls.CHUNK_SIZE} tokens")
        print(f"  Chunk Overlap: {cls.CHUNK_OVERLAP} tokens")
        print(f"  Batch Size: {cls.BATCH_SIZE}")
        
        print("=" * 70)

# Validate on import
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️ Configuration Warning: {e}")
    print("Please ensure your .env file is properly configured.")