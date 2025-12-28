# Quickstart Guide: Book Embeddings Ingestion Pipeline

**Feature**: Deploy book website, generate embeddings, and store in vector database
**Created**: 2025-12-25

## Overview

This guide will help you set up and run the book embeddings ingestion pipeline. The pipeline extracts content from a deployed book website, generates vector embeddings using Cohere, and stores them in Qdrant Cloud.

## Prerequisites

- Python 3.11+
- `uv` package manager installed
- Access to Cohere API (API key required)
- Qdrant Cloud account with API access

## Setup

### 1. Clone and Navigate to Project

```bash
# Navigate to your project root
cd your-project-root
```

### 2. Create Backend Directory

```bash
mkdir backend
cd backend
```

### 3. Initialize Project with uv

```bash
# Initialize a new Python project
uv init
```

### 4. Set Up Environment Variables

Create a `.env` file in the backend directory:

```bash
# .env
BOOK_BASE_URL="https://your-deployed-book-site.com"
COHERE_API_KEY="your-cohere-api-key"
QDRANT_URL="your-qdrant-cloud-url"
QDRANT_API_KEY="your-qdrant-api-key"
CHUNK_SIZE=300
CHUNK_OVERLAP=50
```

## Installation

### 1. Install Dependencies

Add the required dependencies to your project:

```bash
uv add cohere qdrant-client requests beautifulsoup4 python-dotenv
uv add --dev pytest black flake8
```

## Project Structure

After setup, your project should look like this:

```
backend/
├── main.py                 # Main ingestion pipeline
├── pyproject.toml          # Project dependencies
├── .env                    # Environment variables
├── .gitignore              # Git ignore file
└── requirements-dev.txt    # Development dependencies (if needed)
```

## Running the Pipeline

### 1. Basic Execution

```bash
# Run the ingestion pipeline
cd backend
python main.py
```

### 2. With Custom Configuration

```bash
# Run with specific configuration
python main.py --book-url "https://alternative-book.com" --chunk-size 400
```

### 3. Check Status

The pipeline will output logs showing the progress of:
1. Content extraction from the book website
2. Text chunking process
3. Embedding generation
4. Vector storage in Qdrant
5. Validation results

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
3. **Rate Limits**: If you hit API limits, the pipeline includes retry logic with exponential backoff
4. **Memory Issues**: For large books, the pipeline processes content in batches

### Logging

Check the console output for detailed logs about each stage of the pipeline. Errors will be clearly marked with error messages and potential solutions.

## Next Steps

After successful execution:
1. Verify embeddings are stored in your Qdrant collection
2. Test similarity searches to validate embedding quality
3. Set up monitoring for ongoing ingestion if needed
4. Integrate with your RAG application