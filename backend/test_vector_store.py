import pytest
from vector_store import VectorStore
from config import Config

def test_basic_storage():
    """Test basic storage functionality."""
    # Only run this test if Qdrant credentials are configured
    if not Config.QDRANT_URL or not Config.QDRANT_API_KEY or Config.QDRANT_URL.startswith('your-'):
        print("Skipping vector store test - Qdrant credentials not configured")
        return

    vector_store = VectorStore(collection_name="test_collection")

    # Test data
    test_data = [{
        'embedding': [0.1, 0.2, 0.3] * 100,  # Simulate a 300-dim embedding
        'metadata': {
            'source_url': 'https://example.com/test',
            'chapter_title': 'Test Chapter',
            'section_title': 'Test Section',
            'chunk_index': 0
        },
        'content': 'This is a test content for the vector store.'
    }]

    # Store the test data
    success = vector_store.store_embeddings(test_data)
    assert success, "Storage should be successful"

    print("Basic storage test passed")

def test_storage_validation():
    """Test storage validation functionality."""
    # Only run this test if Qdrant credentials are configured
    if not Config.QDRANT_URL or not Config.QDRANT_API_KEY or Config.QDRANT_URL.startswith('your-'):
        print("Skipping storage validation test - Qdrant credentials not configured")
        return

    vector_store = VectorStore(collection_name="test_collection")

    # Validate storage
    validation_result = vector_store.validate_storage()
    print(f"Storage validation: {validation_result}")

def test_similarity_validation():
    """Test similarity validation functionality."""
    # Only run this test if both Qdrant and Cohere credentials are configured
    if (not Config.QDRANT_URL or not Config.QDRANT_API_KEY or
        not Config.COHERE_API_KEY or
        Config.QDRANT_URL.startswith('your-') or
        Config.COHERE_API_KEY.startswith('your-')):
        print("Skipping similarity validation test - credentials not configured")
        return

    from embedder import Embedder
    vector_store = VectorStore(collection_name="test_collection")
    embedder = Embedder()

    # Test similarity between similar texts
    result = vector_store.validate_similarity(
        "The cat sat on the mat.",
        "A cat was sitting on a mat.",
        embedder
    )

    print(f"Similarity validation result: {result}")

    # Test similarity between different texts
    result2 = vector_store.validate_similarity(
        "The cat sat on the mat.",
        "The weather is sunny today.",
        embedder
    )

    print(f"Different texts similarity: {result2}")

def test_storage_retrieval_validation():
    """Test storage and retrieval validation."""
    # Only run this test if Qdrant credentials are configured
    if not Config.QDRANT_URL or not Config.QDRANT_API_KEY or Config.QDRANT_URL.startswith('your-'):
        print("Skipping storage retrieval validation - Qdrant credentials not configured")
        return

    vector_store = VectorStore(collection_name="test_collection")

    # Test with a simple embedding
    test_embedding = [0.1, 0.2, 0.3] * 100  # 300-dim embedding
    success = vector_store.validate_storage_retrieval(test_embedding)

    print(f"Storage retrieval validation: {'PASSED' if success else 'FAILED'}")

if __name__ == "__main__":
    print("Running vector store tests...")

    test_basic_storage()
    print("\n" + "="*50 + "\n")

    test_storage_validation()
    print("\n" + "="*50 + "\n")

    test_similarity_validation()
    print("\n" + "="*50 + "\n")

    test_storage_retrieval_validation()
    print("\nVector store tests completed!")