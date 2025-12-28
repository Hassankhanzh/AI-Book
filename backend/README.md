# Book Embeddings Ingestion Pipeline

This project implements a backend service that extracts content from a deployed book website, generates vector embeddings using Cohere, and stores them in Qdrant Cloud for RAG (Retrieval Augmented Generation) applications.

## Overview

The pipeline performs the following steps:
1. Fetches content from a deployed book website
2. Extracts and chunks the book content
3. Generates embeddings using Cohere models
4. Stores embeddings in Qdrant Cloud with metadata
5. Validates successful ingestion with similarity checks

## Prerequisites

- Python 3.11+
- `uv` package manager installed
- Access to Cohere API (API key required)
- Qdrant Cloud account with API access

## Setup

1. Clone and navigate to the project:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   uv sync --dev
   ```

3. Set up environment variables by creating a `.env` file:
   ```bash
   # .env
   BOOK_BASE_URL="https://your-deployed-book-site.com"
   COHERE_API_KEY="your-cohere-api-key"
   QDRANT_URL="your-qdrant-cloud-url"
   QDRANT_API_KEY="your-qdrant-api-key"
   CHUNK_SIZE=300
   CHUNK_OVERLAP=50
   ```

## Running the Pipeline

### Basic Execution
```bash
cd backend
uv run python main.py
```

### With Custom Configuration
```bash
uv run python main.py --book-url "https://alternative-book.com" --chunk-size 400
```

## Configuration Options

### Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| BOOK_BASE_URL | Base URL of the deployed book website | - (required) |
| COHERE_API_KEY | API key for Cohere embedding service | - (required) |
| QDRANT_URL | URL for Qdrant Cloud instance | - (required) |
| QDRANT_API_KEY | API key for Qdrant Cloud | - (required) |
| CHUNK_SIZE | Number of tokens per text chunk | 300 |
| CHUNK_OVERLAP | Number of overlapping tokens between chunks | 50 |

### Command Line Arguments
The main script supports these optional arguments:
- `--book-url`: Override the book URL from environment
- `--chunk-size`: Override the chunk size from environment
- `--chunk-overlap`: Override the chunk overlap from environment
- `--dry-run`: Run pipeline without storing vectors

## Architecture

The implementation includes the following modules:

- `content_fetcher.py`: Fetches and parses book content from the website
- `chunker.py`: Implements text chunking with configurable size and overlap
- `embedder.py`: Integrates with Cohere API for embedding generation
- `vector_store.py`: Handles storage and retrieval from Qdrant Cloud
- `config.py`: Manages environment variables and configuration
- `retry.py`: Implements retry mechanisms for API calls
- `logging_config.py`: Sets up logging configuration
- `main.py`: Orchestrates the entire pipeline

## Testing

Run the test suite to verify functionality:
```bash
uv run pytest
```

Individual test files:
- `test_chunking.py`: Tests for text chunking functionality
- `test_embeddings.py`: Tests for embedding generation
- `test_vector_store.py`: Tests for vector storage operations
- `test_pipeline.py`: Tests for end-to-end pipeline
- `test_e2e.py`: End-to-end integration tests

## Expected Output

When the pipeline runs successfully, you should see:

1. **Content Extraction**: Log messages showing pages being fetched and parsed
2. **Chunking**: Messages indicating text being split into chunks
3. **Embedding**: Progress indicators for vector generation
4. **Storage**: Confirmation of vectors being stored in Qdrant
5. **Validation**: Similarity check results
6. **Summary**: Final statistics about the ingestion process

## Troubleshooting

### Common Issues
1. **API Key Errors**: Verify your Cohere and Qdrant API keys are correct
2. **URL Access**: Ensure the BOOK_BASE_URL is accessible and returns HTML content
3. **Rate Limits**: The pipeline includes retry logic with exponential backoff
4. **Memory Issues**: For large books, the pipeline processes content in batches

### Logging
Check the console output for detailed logs about each stage of the pipeline. Errors will be clearly marked with error messages and potential solutions.