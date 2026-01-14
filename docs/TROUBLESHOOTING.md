# Troubleshooting Guide

## Common Issues and Solutions

### Azure Connection Issues

**Error**: "401 Unauthorized" when connecting to Azure AI Search

**Solution**:
1. Verify `AZURE_SEARCH_ENDPOINT` is correct (should end with `.search.windows.net`)
2. Check `AZURE_SEARCH_KEY` is the Admin key, not Query key
3. Confirm key hasn't expired
4. Test connectivity with a simple request

**Error**: Cannot connect to Azure OpenAI endpoint

**Solution**:
1. Verify `AZURE_OPENAI_ENDPOINT` format is correct
2. Check API key is still valid
3. Confirm resource is deployed in the correct region
4. Check firewall/network access

### File Processing Issues

**Error**: "No extractor found for .xyz"

**Solution**:
- The file format isn't supported
- Only .txt, .docx, .pdf, .xlsx, .pptx are supported
- Check file extension is correct
- Consider converting to supported format

**Error**: "python-docx not installed"

**Solution**:
```bash
pip install python-docx
```

### Indexing Performance Issues

**Slow vector embeddings**:
- Azure OpenAI API calls are sequential
- Each chunk requires an API call
- Reduce chunk overlap to decrease total chunks
- Consider increasing batch size (uses more memory)

**Out of memory errors**:
- Reduce `BATCH_SIZE` in configuration
- Process smaller directories at a time
- Increase available system memory

## Configuration Validation

Always run configuration validation before indexing:

```python
from config import Config

# Validate basic configuration
Config.validate()

# Validate vector-specific configuration (if using vector indexing)
Config.validate_vector_config()
```

## Monitoring and Logging

Enable debug logging for detailed information:

```bash
# In .env
LOG_LEVEL=DEBUG
```

Check logs in `indexer.log` for detailed error messages and processing steps.

## Testing Configuration

Verify Azure connectivity without indexing:

```python
from config import Config
from src.search import SearchClient

# Test search connection
client = SearchClient()
stats = client.get_index_statistics()
print(stats)
```

## Azure CLI Verification

Verify Azure resources are accessible:

```bash
# Check AI Search resource
az search service show --name your-search-service-name --resource-group your-rg

# Check OpenAI deployment
az cognitiveservices account show --name your-openai-name --resource-group your-rg
```
