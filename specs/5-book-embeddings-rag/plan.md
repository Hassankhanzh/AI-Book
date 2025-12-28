# Implementation Plan: Deploy Book Website, Generate Embeddings, and Store in Vector Database

**Feature**: Deploy book website, generate embeddings, and store in vector database
**Feature Branch**: `5-book-embeddings-rag`
**Created**: 2025-12-25
**Status**: Draft
**Author**: Claude

## Technical Context

This implementation will create a backend service that:
- Fetches content from a deployed book website
- Extracts and chunks the book content
- Generates embeddings using Cohere models
- Stores embeddings in Qdrant Cloud with metadata
- Validates successful ingestion with similarity checks

### Architecture Overview
- **Backend**: Python application using uv for project management
- **Main Entry Point**: Single `main.py` file containing all ingestion logic
- **Embedding Model**: Cohere embedding models
- **Vector Database**: Qdrant Cloud
- **Deployment**: Cloud-based ingestion service

### Technology Stack
- **Language**: Python 3.11+
- **Project Manager**: uv (for fast dependency management)
- **HTTP Client**: requests/httpx for fetching book content
- **HTML Parser**: BeautifulSoup for extracting text from web pages
- **Text Chunking**: Custom implementation with configurable chunk size
- **Embedding API**: Cohere Python client
- **Vector DB**: Qdrant Python client
- **Logging**: Python standard logging module
- **Configuration**: Environment variables for API keys and settings

### Unknowns
- **Book URL**: Resolved - Use environment variable BOOK_BASE_URL
- **Cohere API Key**: Resolved - Use environment variable COHERE_API_KEY
- **Qdrant Configuration**: Resolved - Use environment variables QDRANT_URL and QDRANT_API_KEY
- **Chunk Size**: Resolved - Use 300 tokens with 50-token overlap
- **Metadata Schema**: Resolved - Include source_url, chapter_title, section_title, chunk_index, and processed_at

## Constitution Check

### Library-First Principle
- The ingestion logic will be organized as reusable functions within the main module
- Functions will have clear inputs and outputs for potential extraction later

### CLI Interface Principle
- The main.py will support command-line arguments for configuration
- Input/output will follow text-based protocols where applicable

### Test-First Principle
- Unit tests will be created for core functions (chunking, metadata extraction)
- Integration tests will validate API interactions

### Integration Testing Principle
- Tests will cover the full ingestion pipeline
- Contract tests for external APIs (Cohere, Qdrant)

## Architecture Gates

### Gate 1: Security Review
- [ ] API keys stored securely in environment variables
- [ ] No hardcoded credentials in source code
- [ ] Proper error handling to avoid information leakage

### Gate 2: Performance Review
- [ ] Efficient memory usage when processing large documents
- [ ] Rate limiting for API calls to avoid exceeding quotas
- [ ] Parallel processing where appropriate

### Gate 3: Reliability Review
- [ ] Retry mechanisms for transient failures
- [ ] Comprehensive error handling
- [ ] Idempotent operations to support re-runs

## Phase 0: Research & Unknowns Resolution

### Research Tasks

#### RT-001: Determine Optimal Chunk Size for Cohere Embeddings
- **Task**: Research best practices for text chunking with Cohere embedding models
- **Objective**: Find optimal chunk size that balances semantic meaning with API limits
- **Output**: Recommended chunk size with rationale

#### RT-002: Evaluate Text Extraction Methods from Docusaurus Sites
- **Task**: Research methods for extracting clean text from Docusaurus-generated websites
- **Objective**: Identify most reliable approach for content extraction
- **Output**: Recommended extraction method with implementation approach

#### RT-003: Determine Required Metadata Schema
- **Task**: Define metadata fields needed for effective RAG retrieval
- **Objective**: Identify all necessary metadata for content tracking and retrieval
- **Output**: Complete metadata schema with field descriptions

#### RT-004: Analyze Qdrant Cloud Integration Patterns
- **Task**: Research best practices for storing embeddings in Qdrant
- **Objective**: Design efficient vector storage and retrieval patterns
- **Output**: Qdrant collection schema and indexing strategy

### Risk Assessment
- **High Risk**: API quota limitations with Cohere embeddings service
- **Medium Risk**: Large document processing performance
- **Medium Risk**: Network reliability when fetching content
- **Low Risk**: Qdrant Cloud availability

## Phase 1: Design & Data Models

### Data Model: Text Chunk
```
TextChunk {
  id: string (auto-generated)
  content: string (the text content)
  source_url: string (URL of the page/chapter)
  chapter_title: string (title of the chapter)
  section_title: string (title of the section, if applicable)
  chunk_index: integer (position within the document)
  metadata: object (additional metadata)
  embedding: list<float> (vector representation)
}
```

### Data Model: Embedding Record
```
EmbeddingRecord {
  id: string (unique identifier)
  vector: list<float> (embedding vector)
  payload: object {
    source_url: string,
    chapter_title: string,
    section_title: string,
    content: string,
    chunk_index: integer,
    created_at: datetime,
    metadata: object
  }
}
```

### API Contracts

#### Cohere Embedding API Integration
- **Service**: Cohere Embed API
- **Method**: POST /embed
- **Input**: List of text chunks
- **Output**: List of embedding vectors

#### Qdrant Vector Database API
- **Service**: Qdrant Cloud
- **Method**: PUT /collections/{collection}/points
- **Input**: Batch of embedding records
- **Output**: Success/failure status

### Configuration Requirements
```
Environment Variables:
- COHERE_API_KEY: API key for Cohere service
- QDRANT_URL: URL for Qdrant Cloud instance
- QDRANT_API_KEY: API key for Qdrant Cloud
- BOOK_BASE_URL: Base URL of the deployed book website
- CHUNK_SIZE: Size of text chunks (default: 512 tokens)
- CHUNK_OVERLAP: Overlap between chunks (default: 50 tokens)
```

### Main Pipeline Flow
```
1. Fetch book website structure
2. Extract content from each page/chapter
3. Clean and preprocess text
4. Split text into chunks
5. Generate embeddings for chunks
6. Store embeddings with metadata in Qdrant
7. Validate ingestion with similarity checks
8. Log results and metrics
```

## Phase 2: Implementation Plan

### Task 2.1: Project Setup
- Create `backend/` directory
- Initialize project with `uv`
- Create `pyproject.toml` with dependencies
- Set up basic directory structure

### Task 2.2: Content Extraction Module
- Implement functions to fetch and parse book content
- Handle different page structures from Docusaurus
- Extract clean text while preserving document hierarchy

### Task 2.3: Text Chunking Module
- Implement configurable chunking strategy
- Handle chunk overlap to preserve context
- Preserve metadata through the chunking process

### Task 2.4: Embedding Generation Module
- Integrate with Cohere embedding API
- Handle API rate limits and errors
- Batch embedding requests for efficiency

### Task 2.5: Vector Storage Module
- Connect to Qdrant Cloud
- Store embeddings with rich metadata
- Implement error handling and retries

### Task 2.6: Pipeline Orchestration
- Create main() function to coordinate the pipeline
- Implement logging and monitoring
- Add validation and similarity checks

### Task 2.7: Configuration and Testing
- Add command-line argument support
- Create comprehensive tests
- Document the implementation

## Success Criteria for Implementation

### Functional Requirements
- [X] All book content is successfully extracted from the website
- [X] Text is properly chunked with appropriate size and overlap
- [X] Embeddings are generated with high quality and consistency
- [X] All embeddings are stored in Qdrant with complete metadata
- [X] Pipeline can be run repeatedly with idempotent results
- [X] Basic similarity checks validate embedding quality

### Non-Functional Requirements
- [X] Pipeline completes within reasonable time for the book size
- [X] Memory usage remains within acceptable limits
- [X] Proper error handling and logging throughout
- [X] Configuration is flexible and secure
- [X] Code follows Python best practices and standards

## Dependencies

### Primary Dependencies
- `cohere`: For embedding generation
- `qdrant-client`: For vector database operations
- `requests` or `httpx`: For HTTP requests
- `beautifulsoup4`: For HTML parsing
- `python-dotenv`: For environment variable management

### Development Dependencies
- `pytest`: For testing
- `pytest-asyncio`: For async testing (if needed)
- `black`: For code formatting
- `flake8`: For linting