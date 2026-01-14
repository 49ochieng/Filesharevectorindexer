# File Share Vector Indexer Documentation

## Overview

The File Share Vector Indexer is a professional solution for indexing documents from file shares into Azure AI Search. It supports both traditional full-text search and vector-based semantic search using Azure OpenAI embeddings.

## Architecture

### Core Components

1. **Config** (`config.py`)
   - Centralized configuration management
   - Environment variable handling with validation
   - Support for both standard and vector search configurations

2. **Document Extractors** (`src/extractors.py`)
   - Multi-format document extraction
   - Supported formats: TXT, DOCX, PDF, XLSX, PPTX
   - Metadata extraction (dates, authors, file properties)
   - Factory pattern for flexible extractor selection

3. **Indexers** 
   - **Standard Indexer** (`src/indexer.py`): Full-text search only
   - **Vector Indexer** (`src/vector_indexer.py`): With semantic embeddings

4. **Search Client** (`src/search.py`)
   - Full-text search
   - Vector similarity search
   - Hybrid search combining both approaches
   - Document retrieval and index statistics

## Usage Examples

### Basic Setup

```python
from config import Config
from src.indexer import Indexer

# Validate configuration
Config.validate()

# Create indexer
indexer = Indexer()

# Index a directory
indexer.index_directory("C:\\SharePath")
```

### Vector Indexing

```python
from src.vector_indexer import VectorIndexer

# Create vector indexer
indexer = VectorIndexer()

# Index with embeddings
indexer.index_directory_with_vectors("C:\\SharePath")
```

### Searching

```python
from src.search import SearchClient

# Create search client
client = SearchClient()

# Full-text search
results = client.search("important document", top=5)

# Vector search (requires embedding)
results = client.vector_search(query_vector, top=5)

# Hybrid search
results = client.hybrid_search("important", vector=query_vector, top=5)
```

## Configuration

See `.env.example` for all available configuration options. Key variables:

- `AZURE_SEARCH_ENDPOINT`: Azure AI Search service endpoint
- `AZURE_SEARCH_KEY`: Admin key for Azure AI Search
- `AZURE_OPENAI_ENDPOINT`: Azure OpenAI service endpoint
- `AZURE_OPENAI_KEY`: Azure OpenAI API key
- `FILE_SHARE_PATH`: Path to the file share to index
- `CHUNK_SIZE`: Size of text chunks for indexing (default: 1000 chars)

## Document Processing Pipeline

1. **Document Extraction**: Files are read and content extracted based on file type
2. **Chunking**: Large documents are split into overlapping chunks for better indexing
3. **Embedding** (vector mode): Each chunk is sent to Azure OpenAI for vector embedding
4. **Metadata Enhancement**: File metadata is extracted and attached to chunks
5. **Batch Upload**: Documents are uploaded to Azure AI Search in configurable batches

## Supported File Types

- **Text**: `.txt`
- **Word**: `.docx`, `.doc`
- **PDF**: `.pdf`
- **Excel**: `.xlsx`, `.xls`
- **PowerPoint**: `.pptx`, `.ppt`

## Performance Considerations

- **Batch Size**: Larger batches are faster but use more memory (default: 100)
- **Chunk Size**: Smaller chunks = more documents but better precision (default: 1000 chars)
- **Vector Embeddings**: Each chunk requires an API call to Azure OpenAI
- **Indexing Time**: Scales with file count, size, and embedding generation time

## Error Handling

The system includes comprehensive error handling:
- Unsupported file types are skipped with warnings
- Missing extractors are reported but don't halt processing
- API failures are logged and documented
- Batch processing continues even if individual documents fail

## Logging

Logs are written to both console and file (`indexer.log`). Configure log level with `LOG_LEVEL` environment variable (INFO, DEBUG, WARNING, ERROR).

## Troubleshooting

### "Missing required configuration" error
Ensure all required variables are set in `.env`:
- `AZURE_SEARCH_ENDPOINT`
- `AZURE_SEARCH_KEY`
- `AZURE_OPENAI_ENDPOINT` (for vector indexing)
- `AZURE_OPENAI_KEY` (for vector indexing)

### Extraction errors
Check file format support and ensure dependencies are installed:
```bash
pip install python-docx PyPDF2 openpyxl python-pptx
```

### Low search results quality
- Consider reducing `CHUNK_SIZE` for more granular chunks
- Review Azure AI Search index configuration
- Verify embeddings quality with debug logging

## Future Enhancements

- Support for more file formats (HTML, JSON, XML)
- Incremental indexing and updates
- Custom text preprocessing
- Search result highlighting
- Index deletion and cleanup utilities
