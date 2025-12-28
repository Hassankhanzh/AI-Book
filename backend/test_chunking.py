import pytest
from chunker import TextChunker
from content_fetcher import ContentFetcher

def test_basic_chunking():
    """Test basic chunking functionality."""
    chunker = TextChunker(chunk_size=10, chunk_overlap=2)

    text = "This is a sample text for testing the chunking functionality. It contains multiple sentences."
    chunks = chunker.chunk_text(text)

    assert len(chunks) > 0
    assert all(len(chunk['content']) > 0 for chunk in chunks)
    assert all(chunk['token_count'] <= chunker.chunk_size * 1.1 for chunk in chunks)  # Allow 10% tolerance

    print(f"Created {len(chunks)} chunks from test text")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i}: {chunk['content'][:50]}... (tokens: {chunk['token_count']})")

def test_chunking_with_metadata():
    """Test chunking with metadata preservation."""
    chunker = TextChunker(chunk_size=15, chunk_overlap=3)

    text = "This is a sample text with metadata testing. It should preserve metadata in each chunk."
    metadata = {
        'source_url': 'https://example.com/test',
        'chapter_title': 'Test Chapter',
        'section_title': 'Test Section'
    }

    chunks = chunker.chunk_text(text, metadata)

    assert len(chunks) > 0
    for chunk in chunks:
        assert 'source_url' in chunk['metadata']
        assert 'chapter_title' in chunk['metadata']
        assert chunk['metadata']['source_url'] == metadata['source_url']
        assert chunk['metadata']['chapter_title'] == metadata['chapter_title']

    print(f"Created {len(chunks)} chunks with metadata")

def test_semantic_chunking():
    """Test semantic boundary chunking."""
    chunker = TextChunker(chunk_size=20, chunk_overlap=2)

    text = "This is the first sentence. This is the second sentence.\n\nThis is a new paragraph. It has multiple sentences! Does it work correctly?"
    chunks = chunker.chunk_with_semantic_boundaries(text)

    assert len(chunks) > 0
    print(f"Created {len(chunks)} semantic chunks")
    for i, chunk in enumerate(chunks):
        print(f"Semantic Chunk {i}: {chunk['content'][:50]}...")

if __name__ == "__main__":
    print("Running chunking tests...")
    test_basic_chunking()
    print("\n" + "="*50 + "\n")
    test_chunking_with_metadata()
    print("\n" + "="*50 + "\n")
    test_semantic_chunking()
    print("\nAll tests completed!")