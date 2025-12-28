# Data Model: Book Embeddings RAG System

**Feature**: Deploy book website, generate embeddings, and store in vector database
**Created**: 2025-12-25
**Status**: Draft

## Entity: TextChunk

**Description**: Represents a segment of book content that will be converted to an embedding

**Fields**:
- `id` (string): Unique identifier for the chunk (UUID)
- `content` (string): The actual text content of the chunk
- `source_url` (string): URL of the source page/chapter
- `chapter_title` (string): Title of the chapter containing this chunk
- `section_title` (string): Title of the section (if applicable)
- `chunk_index` (integer): Sequential position of this chunk within the document
- `content_preview` (string): First 100 characters of content for debugging
- `created_at` (datetime): Timestamp when the chunk was created
- `token_count` (integer): Number of tokens in the content

**Validation Rules**:
- `content` must not be empty
- `source_url` must be a valid URL format
- `chunk_index` must be non-negative
- `token_count` must be between 1 and 512 (for Cohere API limits)

## Entity: EmbeddingVector

**Description**: Represents the vector embedding of a text chunk

**Fields**:
- `id` (string): Unique identifier matching the TextChunk
- `vector` (list<float>): The embedding vector (dimension depends on model)
- `text_chunk_id` (string): Reference to the source TextChunk
- `model_name` (string): Name of the embedding model used
- `model_version` (string): Version of the embedding model
- `created_at` (datetime): Timestamp when the embedding was generated

**Validation Rules**:
- `vector` must have consistent dimensionality
- `text_chunk_id` must reference an existing TextChunk
- `model_name` must be a valid Cohere model identifier

## Entity: EmbeddingRecord (Qdrant Payload)

**Description**: Complete record stored in Qdrant vector database

**Fields**:
- `id` (string): Unique identifier for the record
- `vector` (list<float>): The embedding vector
- `payload` (object): Contains all metadata fields:
  - `source_url` (string): URL of the source page/chapter
  - `chapter_title` (string): Title of the chapter
  - `section_title` (string): Title of the section
  - `chunk_index` (integer): Position within the document
  - `content` (string): Original text content
  - `content_preview` (string): First 100 characters
  - `token_count` (integer): Number of tokens in content
  - `created_at` (datetime): Timestamp of processing
  - `model_name` (string): Name of the embedding model
  - `metadata` (object): Additional metadata as key-value pairs

**Validation Rules**:
- All payload fields must be properly formatted
- `vector` dimension must match collection schema
- Required fields in payload must not be null

## Entity: ProcessingLog

**Description**: Log record for tracking ingestion pipeline progress

**Fields**:
- `id` (string): Unique identifier for the log entry
- `operation` (string): Type of operation (fetch, chunk, embed, store)
- `status` (string): Status of the operation (success, error, in_progress)
- `source_url` (string): URL of the source being processed
- `details` (string): Additional details about the operation
- `timestamp` (datetime): When the log entry was created
- `error_message` (string): Error details if operation failed

**Validation Rules**:
- `operation` must be one of the defined operation types
- `status` must be one of: success, error, in_progress
- `timestamp` must be in ISO 8601 format

## Entity: SimilarityValidation

**Description**: Record for tracking similarity validation results

**Fields**:
- `id` (string): Unique identifier for the validation
- `chunk1_id` (string): ID of the first chunk in comparison
- `chunk2_id` (string): ID of the second chunk in comparison
- `similarity_score` (float): Cosine similarity between embeddings (0.0 to 1.0)
- `expected_relationship` (string): Expected relationship (related, unrelated)
- `validation_result` (boolean): Whether similarity meets expectations
- `threshold_used` (float): Threshold used for validation
- `created_at` (datetime): Timestamp of validation

**Validation Rules**:
- `similarity_score` must be between 0.0 and 1.0
- `threshold_used` must be between 0.0 and 1.0
- `chunk1_id` and `chunk2_id` must reference existing chunks

## Relationships

```
TextChunk (1) → (1) EmbeddingVector
TextChunk (1) → (1) EmbeddingRecord
ProcessingLog (N) ← (1) TextChunk
SimilarityValidation (N) → (2) TextChunk
```

## State Transitions

### TextChunk States
- `created`: Chunk has been extracted but not processed
- `chunked`: Content has been properly segmented
- `embedded`: Embedding has been generated
- `stored`: Embedding has been stored in vector database

### ProcessingLog States
- `in_progress`: Operation is currently running
- `success`: Operation completed successfully
- `error`: Operation failed with an error

## Schema Evolution Strategy

1. **Backward Compatibility**: New fields in payloads are optional initially
2. **Versioning**: Major schema changes increment version numbers
3. **Migration**: Scripts provided for data migration between versions
4. **Deprecation**: Old fields are marked deprecated before removal