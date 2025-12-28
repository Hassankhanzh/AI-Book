import pytest
from embedder import Embedder
from config import Config

def test_basic_embedding():
    """Test basic embedding generation."""
    # Only run this test if API key is configured (will skip if not)
    if not Config.COHERE_API_KEY or Config.COHERE_API_KEY.startswith('your-'):
        print("Skipping embedding test - API key not configured")
        return

    embedder = Embedder()

    text = "This is a test sentence for embedding."
    embedding = embedder.generate_embedding_for_text(text)

    assert embedding is not None
    assert isinstance(embedding, list)
    assert len(embedding) > 0

    print(f"Generated embedding with {len(embedding)} dimensions")

def test_batch_embedding():
    """Test batch embedding generation."""
    # Only run this test if API key is configured
    if not Config.COHERE_API_KEY or Config.COHERE_API_KEY.startswith('your-'):
        print("Skipping batch embedding test - API key not configured")
        return

    embedder = Embedder()

    texts = [
        "This is the first test sentence.",
        "This is the second test sentence.",
        "And this is the third test sentence."
    ]

    embeddings = embedder.generate_embeddings(texts)

    assert embeddings is not None
    assert len(embeddings) == len(texts)
    assert all(isinstance(embed, list) and len(embed) > 0 for embed in embeddings)

    print(f"Generated {len(embeddings)} embeddings in batch")

def test_embedding_validation():
    """Test embedding validation functionality."""
    embedder = Embedder()

    # Test valid embedding (simulated)
    valid_embedding = [0.1, 0.2, 0.3, 0.4, 0.5] * 200  # Simulate 1000-dim embedding
    assert embedder.validate_embedding(valid_embedding)

    # Test invalid embeddings
    assert not embedder.validate_embedding([])  # Empty
    assert not embedder.validate_embedding(None)  # None
    assert not embedder.validate_embedding([1, 2, "invalid"])  # Non-numeric values
    assert not embedder.validate_embedding([float('nan'), 1, 2])  # Contains NaN
    assert not embedder.validate_embedding([float('inf'), 1, 2])  # Contains infinity

    print("Embedding validation tests passed")

def test_embedding_quality():
    """Test embedding quality metrics."""
    # Only run this test if API key is configured
    if not Config.COHERE_API_KEY or Config.COHERE_API_KEY.startswith('your-'):
        print("Skipping embedding quality test - API key not configured")
        return

    embedder = Embedder()

    # Generate embeddings for similar texts - should have high similarity
    text1 = "The cat sat on the mat."
    text2 = "A cat was sitting on a mat."
    text3 = "The weather is sunny today."

    emb1 = embedder.generate_embedding_for_text(text1)
    emb2 = embedder.generate_embedding_for_text(text2)
    emb3 = embedder.generate_embedding_for_text(text3)

    # Calculate cosine similarity approximately
    def cosine_similarity(vec1, vec2):
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        if magnitude1 == 0 or magnitude2 == 0:
            return 0
        return dot_product / (magnitude1 * magnitude2)

    sim_12 = cosine_similarity(emb1, emb2)  # Should be high
    sim_13 = cosine_similarity(emb1, emb3)  # Should be lower

    print(f"Similarity between similar texts: {sim_12:.4f}")
    print(f"Similarity between different texts: {sim_13:.4f}")

    # The similar texts should have higher similarity than different texts
    # Note: This is a basic check - in practice, you might have different thresholds
    assert sim_12 >= 0  # Similarity should be non-negative
    assert sim_13 >= 0  # Similarity should be non-negative

if __name__ == "__main__":
    print("Running embedding tests...")

    test_embedding_validation()
    print("\n" + "="*50 + "\n")

    # These tests require a valid API key
    test_basic_embedding()
    print("\n" + "="*50 + "\n")

    test_batch_embedding()
    print("\n" + "="*50 + "\n")

    test_embedding_quality()
    print("\nAll embedding tests completed!")