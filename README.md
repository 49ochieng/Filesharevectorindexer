# File Share Indexer for Azure AI Search

A professional, reusable solution for indexing file shares into Azure AI Search with support for vector embeddings and semantic search.

## Features

- 🔍 **Full-text search** with Azure AI Search
- 🧠 **Vector embeddings** using Azure OpenAI
- 🎯 **Semantic search** with intelligent reranking
- 📄 **Multiple file formats**: DOCX, PDF, XLSX, TXT, PPTX
- 🔄 **Smart chunking** for large documents
- 🔐 **Secure configuration** with environment variables
- 📊 **Metadata extraction** (dates, authors, file properties)
- 🚀 **Batch processing** for performance

## Prerequisites

- Python 3.9 or higher
- Azure AI Search service (Basic tier or higher for vector search)
- Azure OpenAI service (for vector embeddings)
- Access to file share (network drive or local folder)

## Quick Start

### 1. Clone and Setup
```bash
git clone https://github.com/yourusername/fileshare-indexer.git
cd fileshare-indexer

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Copy the example environment file and fill in your values:
```bash
cp .env.example .env
```

Edit `.env` with your Azure credentials:
```env
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_KEY=your-key-here
AZURE_OPENAI_ENDPOINT=https://your-openai.cognitiveservices.azure.com
AZURE_OPENAI_KEY=your-key-here
FILE_SHARE_PATH=\\\\SERVER\\Share
```

### 3. Create Index
```bash
# For standard text search
python scripts/create_index.py

# For vector + semantic search
python scripts/create_vector_index.py
```

### 4. Index Files
```bash
# Standard indexing
python scripts/index_files.py

# Vector indexing (with embeddings)
python scripts/index_files_vector.py
```

### 5. Search
```bash
python scripts/search_demo.py
```

## Project Structure
```
FileShareIndexer/
├── .env                    # Your configuration (not committed)
├── .env.example           # Configuration template
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── src/                  # Core library code
│   ├── indexer.py
│   ├── vector_indexer.py
│   ├── search.py
│   └── extractors.py
│
├── scripts/              # Executable scripts
│   ├── create_index.py
│   ├── create_vector_index.py
│   ├── index_files.py
│   ├── index_files_vector.py
│   └── search_demo.py
│
└── tests/               # Unit tests
    └── test_indexer.py
```

## Configuration Options

All configuration is managed through environment variables in `.env`:

| Variable | Description | Required |
|----------|-------------|----------|
| `AZURE_SEARCH_ENDPOINT` | Azure AI Search endpoint URL | ✅ |
| `AZURE_SEARCH_KEY` | Admin API key | ✅ |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint | For vector search |
| `AZURE_OPENAI_KEY` | Azure OpenAI key | For vector search |
| `FILE_SHARE_PATH` | Path to file share | ✅ |
| `SUPPORTED_EXTENSIONS` | File types to index | Optional |
| `CHUNK_SIZE` | Tokens per chunk | Optional |

See `.env.example` for complete list.

## Usage Examples

### Basic Indexing
```python
from config import Config
from src.indexer import FileIndexer

indexer = FileIndexer()
indexer.index_directory(Config.FILE_SHARE_PATH)
```

### Vector Search
```python
from src.search import VectorSearch

search = VectorSearch()
results = search.semantic_search("employee benefits")
```

### Filtered Search
```python
results = search.filtered_search(
    query="quarterly report",
    extension=".pdf",
    date_from="2024-01-01T00:00:00Z"
)
```

## Connecting to AI Foundry

1. In Azure AI Foundry, create a new agent
2. Add knowledge source → Azure AI Search
3. Enter your index details:
   - Endpoint: From `AZURE_SEARCH_ENDPOINT`
   - Index: From `AZURE_SEARCH_VECTOR_INDEX_NAME`
   - Key: From `AZURE_SEARCH_KEY`

## Development

### Running Tests
```bash
pytest tests/
```

### Adding New File Types

Edit `src/extractors.py` and add extraction logic for your file type.

## Deployment

### Windows Task Scheduler

Schedule regular indexing runs:
```powershell
# See docs/DEPLOYMENT.md for detailed instructions
```

### Azure Functions

Deploy as serverless function for automatic updates.

## Security Notes

⚠️ **NEVER commit `.env` file to version control**
- `.env` contains sensitive credentials
- Use `.env.example` as template
- Add `.env` to `.gitignore` (already included)

## Troubleshooting

### "Configuration Warning: Missing required configuration"
- Ensure `.env` file exists
- Check all required variables are set
- Run `python -c "from config import Config; Config.print_config()"`

### "Failed to resolve hostname"
- Check `AZURE_SEARCH_ENDPOINT` format
- Must include `https://`

### Vector search not working
- Verify Basic tier or higher
- Check `AZURE_OPENAI_*` variables
- Run `Config.validate_vector_config()`

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues or questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review documentation in `docs/`

## Acknowledgments

Built with:
- Azure AI Search
- Azure OpenAI
- Python Azure SDKs

---

Made with ❤️ for intelligent document search