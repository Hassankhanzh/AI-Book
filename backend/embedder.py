import cohere
from typing import List, Dict, Any
import logging
import time
from config import Config
from retry import retry

logger = logging.getLogger(__name__)

class Embedder:
    """
    Class to handle embedding generation using Cohere API.
    """

    def __init__(self):
        """Initialize the embedder with Cohere client."""
        if not Config.COHERE_API_KEY:
            raise ValueError("COHERE_API_KEY environment variable is not set")

        self.client = cohere.Client(Config.COHERE_API_KEY)
        self.model = 'embed-multilingual-v3.0'  # Using multilingual model for broader text support
        # Rate limiting: Cohere API has quotas, so we implement basic rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # Minimum time between requests in seconds

    def _rate_limit(self):
        """Implement rate limiting to avoid exceeding API quotas."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    @retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(Exception,))
    def generate_embeddings(self, texts: List[str], batch_size: int = 96) -> List[List[float]]:
        """
        Generate embeddings for a list of texts using Cohere API.

        Args:
            texts: List of text strings to embed
            batch_size: Number of texts to process in each batch (Cohere max is 96)

        Returns:
            List of embedding vectors (each vector is a list of floats)
        """
        if not texts:
            return []

        all_embeddings = []

        # Process in batches to respect API limits
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]

            # Implement rate limiting before each API call
            self._rate_limit()

            try:
                response = self.client.embed(
                    texts=batch,
                    model=self.model,
                    input_type="search_document"  # Optimize for search use case
                )

                batch_embeddings = [embedding for embedding in response.embeddings]
                all_embeddings.extend(batch_embeddings)

                logger.info(f"Generated embeddings for batch {i//batch_size + 1}: {len(batch)} texts")

            except Exception as e:
                logger.error(f"Error generating embeddings for batch {i//batch_size + 1}: {str(e)}")
                raise

        logger.info(f"Successfully generated embeddings for {len(texts)} texts")
        return all_embeddings

    def generate_embedding_for_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text string to embed

        Returns:
            Embedding vector as a list of floats
        """
        embeddings = self.generate_embeddings([text])
        return embeddings[0] if embeddings else []

    def validate_embedding(self, embedding: List[float]) -> bool:
        """
        Validate that an embedding is properly formed.

        Args:
            embedding: Embedding vector to validate

        Returns:
            True if embedding is valid, False otherwise
        """
        if not embedding or not isinstance(embedding, list):
            return False

        # Check that all values are numbers
        if not all(isinstance(val, (int, float)) for val in embedding):
            return False

        # Basic dimension check (Cohere embeddings are typically 1024 dimensions for multilingual-v3.0)
        expected_dimension = self.get_embedding_dimension()
        if expected_dimension > 0 and len(embedding) != expected_dimension:
            logger.warning(f"Embedding dimension mismatch: expected {expected_dimension}, got {len(embedding)}")
            return False

        # Check for NaN or infinity values
        if any(val != val or val == float('inf') or val == float('-inf') for val in embedding):
            logger.error("Embedding contains NaN or infinity values")
            return False

        return True

    def validate_embeddings_batch(self, embeddings: List[List[float]]) -> Dict[str, Any]:
        """
        Validate a batch of embeddings and return validation statistics.

        Args:
            embeddings: List of embedding vectors to validate

        Returns:
            Dictionary with validation statistics
        """
        if not embeddings:
            return {
                'total': 0,
                'valid': 0,
                'invalid': 0,
                'valid_ratio': 0.0,
                'dimension_issues': 0,
                'value_issues': 0
            }

        total = len(embeddings)
        valid_count = 0
        dimension_issues = 0
        value_issues = 0

        for embedding in embeddings:
            if self.validate_embedding(embedding):
                valid_count += 1
            else:
                # Determine the type of issue
                if len(embedding) != self.get_embedding_dimension():
                    dimension_issues += 1
                else:
                    if any(val != val or val == float('inf') or val == float('-inf') for val in embedding):
                        value_issues += 1

        invalid_count = total - valid_count

        return {
            'total': total,
            'valid': valid_count,
            'invalid': invalid_count,
            'valid_ratio': valid_count / total if total > 0 else 0,
            'dimension_issues': dimension_issues,
            'value_issues': value_issues
        }

    def get_embedding_dimension(self) -> int:
        """
        Get the expected dimension of embeddings from the model.

        Returns:
            Dimension of embeddings
        """
        # Test with a simple text to determine actual dimension
        test_embedding = self.generate_embedding_for_text("test")
        return len(test_embedding) if test_embedding else 0

    def batch_generate_with_metadata(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate embeddings for chunks while preserving metadata.

        Args:
            chunks: List of chunk dictionaries with 'content' and 'metadata'

        Returns:
            List of chunk dictionaries with embeddings added
        """
        if not chunks:
            logger.info("No chunks provided for embedding generation")
            return []

        # Extract just the text content for embedding
        texts = [chunk['content'] for chunk in chunks]

        logger.info(f"Starting embedding generation for {len(texts)} chunks")

        # Generate embeddings
        embeddings = self.generate_embeddings(texts)

        # Log metrics about the embedding process
        if embeddings:
            validation_stats = self.validate_embeddings_batch(embeddings)
            logger.info(f"Embedding validation results: {validation_stats}")

            # Log additional metrics
            avg_dimension = sum(len(embed) for embed in embeddings) / len(embeddings) if embeddings else 0
            logger.info(f"Average embedding dimension: {avg_dimension:.2f}")

            # Calculate some basic statistics about embedding values
            all_values = [val for embed in embeddings for val in embed]
            if all_values:
                avg_value = sum(all_values) / len(all_values)
                logger.info(f"Average embedding value: {avg_value:.4f}")

        # Combine with original metadata
        result = []
        for i, chunk in enumerate(chunks):
            chunk_with_embedding = chunk.copy()
            chunk_with_embedding['embedding'] = embeddings[i] if i < len(embeddings) else None
            result.append(chunk_with_embedding)

        logger.info(f"Successfully added embeddings to {len(result)} chunks")
        return result