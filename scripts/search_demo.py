"""
Demo search script showing different search capabilities
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from src.search import SearchClient
import logging

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_results(results, search_type="Search"):
    """Pretty print search results"""
    print(f"\n{'=' * 70}")
    print(f"{search_type} Results ({len(results)} found)")
    print('=' * 70)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result.get('title', 'Untitled')}")
        print(f"   File: {result.get('filePath', 'N/A')}")
        print(f"   Score: {result.get('@search.score', 'N/A')}")
        content = result.get('content', '')[:200]
        print(f"   Preview: {content}...")


def main():
    print("File Share Vector Indexer - Search Demo")
    print("=" * 70)
    
    # Use vector index if available, otherwise standard index
    try:
        client = SearchClient(Config.AZURE_SEARCH_VECTOR_INDEX_NAME)
        print(f"Using index: {Config.AZURE_SEARCH_VECTOR_INDEX_NAME}")
    except:
        client = SearchClient(Config.AZURE_SEARCH_INDEX_NAME)
        print(f"Using index: {Config.AZURE_SEARCH_INDEX_NAME}")
    
    # Get index statistics
    stats = client.get_index_statistics()
    if stats:
        print(f"\nIndex Statistics:")
        print(f"  Documents: {stats.get('documentCount', 'N/A')}")
        print(f"  Storage: {stats.get('storageSize', 'N/A')} bytes")
    
    # Interactive search
    while True:
        print("\n" + "=" * 70)
        query = input("Enter search query (or 'quit' to exit): ").strip()
        
        if query.lower() == 'quit':
            break
        
        if not query:
            continue
        
        try:
            results = client.search(query, top=5)
            print_results(results, "Full-Text Search")
        
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")


if __name__ == "__main__":
    main()
