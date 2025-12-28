#!/usr/bin/env python3
"""
Comprehensive test suite for the full ingestion pipeline.
"""

import unittest
import tempfile
import os
from unittest.mock import patch, MagicMock
from config import Config
from content_fetcher import ContentFetcher
from chunker import TextChunker
from embedder import Embedder
from vector_store import VectorStore
from main import main


class TestPipeline(unittest.TestCase):
    """Test suite for the full ingestion pipeline."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Tear down test fixtures after each test method."""
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_config_validation(self):
        """Test configuration validation."""
        # Test with valid configuration
        with patch.dict(os.environ, {
            'COHERE_API_KEY': 'test-key',
            'QDRANT_URL': 'https://test.qdrant.tech',
            'QDRANT_API_KEY': 'test-key',
            'BOOK_BASE_URL': 'https://test.com'
        }):
            # Reload config to pick up environment variables
            import importlib
            import config
            importlib.reload(config)
            from config import Config

            # This should not raise an exception
            Config.validate()

    def test_content_fetcher_initialization(self):
        """Test ContentFetcher initialization."""
        fetcher = ContentFetcher()
        self.assertIsNotNone(fetcher.session)

    def test_text_chunker_basic_functionality(self):
        """Test basic text chunking functionality."""
        chunker = TextChunker(chunk_size=10, chunk_overlap=2)

        text = "This is a sample text for testing the chunking functionality."
        chunks = chunker.chunk_text(text)

        self.assertGreater(len(chunks), 0)
        self.assertTrue(all(len(chunk['content']) > 0 for chunk in chunks))

    def test_text_chunker_with_metadata(self):
        """Test text chunking with metadata preservation."""
        chunker = TextChunker(chunk_size=15, chunk_overlap=3)

        text = "This is a sample text with metadata testing."
        metadata = {
            'source_url': 'https://example.com/test',
            'chapter_title': 'Test Chapter'
        }

        chunks = chunker.chunk_text(text, metadata)

        self.assertGreater(len(chunks), 0)
        for chunk in chunks:
            self.assertIn('source_url', chunk['metadata'])
            self.assertEqual(chunk['metadata']['source_url'], metadata['source_url'])

    @patch('cohere.Client')
    def test_embedder_initialization(self, mock_cohere_client):
        """Test Embedder initialization."""
        # Mock the Cohere client
        mock_client_instance = MagicMock()
        mock_cohere_client.return_value = mock_client_instance

        with patch.dict(os.environ, {'COHERE_API_KEY': 'test-key'}):
            import importlib
            import config
            importlib.reload(config)
            from config import Config

            embedder = Embedder()
            self.assertIsNotNone(embedder.client)

    def test_vector_store_initialization(self):
        """Test VectorStore initialization."""
        # Mock Qdrant client to avoid actual API calls
        with patch('qdrant_client.QdrantClient') as mock_qdrant:
            mock_client_instance = MagicMock()
            mock_qdrant.return_value = mock_client_instance
            mock_client_instance.get_collection.side_effect = Exception("Collection doesn't exist")
            mock_client_instance.create_collection.return_value = None

            with patch.dict(os.environ, {
                'QDRANT_URL': 'https://test.qdrant.tech',
                'QDRANT_API_KEY': 'test-key'
            }):
                import importlib
                import config
                importlib.reload(config)
                from config import Config

                vector_store = VectorStore()
                self.assertIsNotNone(vector_store.client)

    def test_chunker_semantic_boundaries(self):
        """Test chunking with semantic boundaries."""
        chunker = TextChunker(chunk_size=20, chunk_overlap=2)

        text = "This is the first sentence. This is the second sentence.\n\nThis is a new paragraph. It has multiple sentences! Does it work correctly?"
        chunks = chunker.chunk_with_semantic_boundaries(text)

        self.assertGreater(len(chunks), 0)
        for chunk in chunks:
            self.assertLessEqual(chunk['token_count'], chunker.chunk_size * 1.1)  # Allow 10% tolerance

    def test_embedding_validation(self):
        """Test embedding validation functionality."""
        embedder = Embedder()

        # Test valid embedding
        valid_embedding = [0.1, 0.2, 0.3] * 100  # Simulate 300-dim embedding
        self.assertTrue(embedder.validate_embedding(valid_embedding))

        # Test invalid embeddings
        self.assertFalse(embedder.validate_embedding([]))  # Empty
        self.assertFalse(embedder.validate_embedding([1, 2, "invalid"]))  # Non-numeric
        self.assertFalse(embedder.validate_embedding(None))  # None

    def test_pipeline_with_mocked_dependencies(self):
        """Test the pipeline with mocked dependencies."""
        # This test would require mocking all external dependencies
        # to run the full pipeline without actual API calls
        pass


def run_tests():
    """Run the test suite."""
    # Create a test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPipeline)

    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return the number of failures and errors
    return len(result.failures) + len(result.errors)


if __name__ == "__main__":
    print("Running comprehensive pipeline tests...")
    num_errors = run_tests()

    if num_errors == 0:
        print("\nAll tests passed! ✓")
    else:
        print(f"\n{num_errors} tests failed! ✗")

    exit(num_errors)