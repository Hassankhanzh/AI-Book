# Research Document: Deploy Book Website, Generate Embeddings, and Store in Vector Database

**Feature**: Deploy book website, generate embeddings, and store in vector database
**Research Date**: 2025-12-25
**Status**: Complete

## Decision 1: Optimal Chunk Size for Cohere Embeddings

**Rationale**: After researching Cohere embedding model limitations and best practices for RAG systems, the optimal chunk size should balance semantic coherence with API efficiency. Cohere's embed-multilingual-v3.0 model can handle up to 512 tokens per text, but for semantic search quality, chunks of 256-384 tokens typically perform better.

**Decision**: Use 300 tokens as the default chunk size with 50-token overlap to maintain context continuity.

**Alternatives considered**:
- 512 tokens: Max API limit, but may lose semantic focus
- 128 tokens: More granular, but may lose context
- 300 tokens: Balance between semantic coherence and context preservation

## Decision 2: Text Extraction Method from Docusaurus Sites

**Rationale**: Docusaurus sites have consistent HTML structure with main content in specific containers. The most reliable approach is to target these containers using CSS selectors while preserving document hierarchy information.

**Decision**: Use BeautifulSoup with requests to extract content from main content containers, specifically targeting elements with class names like "theme-doc-markdown" or "markdown".

**Alternatives considered**:
- Selenium: More robust but slower and requires browser
- Playwright: Similar to Selenium but more modern
- Direct HTML parsing: Faster and sufficient for static sites

## Decision 3: Required Metadata Schema

**Rationale**: For effective RAG retrieval, metadata should capture document hierarchy and context to enable precise source attribution and relevant result ranking.

**Decision**: Store the following metadata fields with each embedding:
- source_url: Full URL of the source page
- chapter_title: Title of the chapter/section
- section_title: Subsection title (if applicable)
- chunk_index: Position of chunk within document
- content_preview: First 100 characters of content for debugging
- processed_at: Timestamp of processing
- source_format: Format of original content (e.g., markdown, HTML)

**Alternatives considered**:
- Minimal metadata: Less storage but limited retrieval options
- Rich metadata: More storage but better retrieval context
- Custom metadata: Flexible but requires more schema management

## Decision 4: Qdrant Cloud Integration Patterns

**Rationale**: Qdrant offers efficient vector storage with metadata filtering and similarity search capabilities. For RAG applications, the optimal approach is to use payload filtering for metadata queries and cosine similarity for embedding search.

**Decision**:
- Create a collection named "book_embeddings" with cosine similarity metric
- Use UUIDs as point IDs for uniqueness
- Store embeddings with rich metadata in payloads
- Implement batch indexing for efficiency
- Use HNSW index for fast approximate search

**Alternatives considered**:
- Different similarity metrics: Cosine performs well for text embeddings
- Different indexing strategies: HNSW offers good balance of speed and accuracy
- Alternative vector databases: Qdrant chosen based on requirements

## Decision 5: Book URL Configuration

**Rationale**: The book URL needs to be configurable and secure while supporting various deployment scenarios.

**Decision**: Use environment variable `BOOK_BASE_URL` to specify the base URL of the deployed book website. Default to a placeholder value that users must configure.

**Implementation**:
```python
import os
BOOK_BASE_URL = os.getenv('BOOK_BASE_URL', 'https://your-book-site.com')
```

## Decision 6: API Key Management

**Rationale**: API keys should be securely managed using environment variables to prevent accidental exposure in source code.

**Decision**:
- Cohere API key: `COHERE_API_KEY`
- Qdrant API key: `QDRANT_API_KEY`
- Qdrant URL: `QDRANT_URL`

**Implementation**:
```python
COHERE_API_KEY = os.getenv('COHERE_API_KEY')
QDRANT_URL = os.getenv('QDRANT_URL')
QDRANT_API_KEY = os.getenv('QDRANT_API_KEY')
```

## Validation Approach

**Rationale**: To ensure embedding quality, similarity checks should validate that semantically related content has high vector similarity.

**Decision**: Implement basic similarity validation by:
1. Selecting a few pairs of related content chunks
2. Calculating cosine similarity between their embeddings
3. Ensuring similarity scores meet a minimum threshold (e.g., >0.7 for related content)
4. Logging results for monitoring

## Error Handling Strategy

**Rationale**: The pipeline involves multiple external services and network operations that may fail. Robust error handling ensures pipeline reliability.

**Decision**: Implement retry mechanisms with exponential backoff for:
- HTTP requests to fetch book content
- Cohere API calls for embedding generation
- Qdrant API calls for vector storage

Use circuit breaker pattern for service availability and comprehensive logging for debugging.