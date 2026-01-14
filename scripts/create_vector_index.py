"""
Create a vector-enabled index in Azure AI Search
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from config import Config

def create_vector_index():
    """Create index with vector search and semantic configuration"""
    
    Config.validate()
    Config.validate_vector_config()
    
    index_definition = {
        "name": Config.AZURE_SEARCH_VECTOR_INDEX_NAME,
        "fields": [
            {"name": "id", "type": "Edm.String", "key": True, "searchable": False},
            {"name": "content", "type": "Edm.String", "searchable": True, "analyzer": "en.microsoft"},
            {"name": "chunk", "type": "Edm.String", "searchable": True, "analyzer": "en.microsoft"},
            {
                "name": "contentVector",
                "type": "Collection(Edm.Single)",
                "searchable": True,
                "dimensions": 3072,
                "vectorSearchProfile": "vector-profile"
            },
            {"name": "title", "type": "Edm.String", "searchable": True, "filterable": True, "sortable": True},
            {"name": "name", "type": "Edm.String", "searchable": True, "filterable": True},
            {"name": "filePath", "type": "Edm.String", "searchable": True, "filterable": True},
            {"name": "extension", "type": "Edm.String", "filterable": True, "facetable": True},
            {"name": "size", "type": "Edm.Int64", "filterable": True, "sortable": True},
            {"name": "createdDateTime", "type": "Edm.DateTimeOffset", "filterable": True, "sortable": True},
            {"name": "modifiedDateTime", "type": "Edm.DateTimeOffset", "filterable": True, "sortable": True},
            {"name": "createdBy", "type": "Edm.String", "filterable": True, "facetable": True},
            {"name": "lastModifiedBy", "type": "Edm.String", "filterable": True, "facetable": True},
            {"name": "fileType", "type": "Edm.String", "filterable": True, "facetable": True},
            {"name": "url", "type": "Edm.String", "searchable": False},
            {"name": "chunkNumber", "type": "Edm.Int32", "filterable": True, "sortable": True},
            {"name": "totalChunks", "type": "Edm.Int32", "filterable": True}
        ],
        "vectorSearch": {
            "algorithms": [
                {
                    "name": "hnsw-algorithm",
                    "kind": "hnsw",
                    "hnswParameters": {
                        "metric": "cosine",
                        "m": 4,
                        "efConstruction": 400,
                        "efSearch": 500
                    }
                }
            ],
            "profiles": [
                {
                    "name": "vector-profile",
                    "algorithm": "hnsw-algorithm"
                }
            ]
        },
        "semantic": {
            "configurations": [
                {
                    "name": "semantic-config",
                    "prioritizedFields": {
                        "titleField": {"fieldName": "title"},
                        "prioritizedContentFields": [
                            {"fieldName": "chunk"},
                            {"fieldName": "content"}
                        ],
                        "prioritizedKeywordsFields": [
                            {"fieldName": "name"},
                            {"fieldName": "extension"}
                        ]
                    }
                }
            ]
        }
    }
    
    url = f"{Config.AZURE_SEARCH_ENDPOINT}/indexes?api-version=2023-11-01"
    headers = {
        "Content-Type": "application/json",
        "api-key": Config.AZURE_SEARCH_KEY
    }
    
    print(f"Creating vector-enabled index: '{Config.AZURE_SEARCH_VECTOR_INDEX_NAME}'")
    print(f"Vector dimensions: 3072 (text-embedding-3-large)")
    print(f"Semantic search: Enabled\n")
    
    try:
        response = requests.post(url, headers=headers, json=index_definition)
        
        if response.status_code in [200, 201]:
            print("✅ Vector index created successfully!")
            print(f"   - Text search: Enabled")
            print(f"   - Vector search: Enabled (HNSW algorithm)")
            print(f"   - Semantic ranking: Enabled")
            print(f"   - Hybrid search: Supported")
            return True
        elif response.status_code == 204:
            print("✅ Index already exists!")
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("CREATING VECTOR-ENABLED INDEX WITH SEMANTIC SEARCH")
    print("=" * 70)
    print()
    
    Config.print_config()
    print()
    
    if create_vector_index():
        print("\n✨ Index ready for vector embeddings!")
        print("   Next: Run 'python scripts/index_files_vector.py'")
    else:
        print("\n❌ Failed to create index")