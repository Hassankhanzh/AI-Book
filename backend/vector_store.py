import uuid
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import PointStruct
import logging
from config import Config
from retry import retry

logger = logging.getLogger(__name__)

class VectorStore:
    """
    Class to handle storage and retrieval of embeddings in Qdrant vector database.
    """

    def __init__(self, collection_name: str = "book_embeddings"):
        """Initialize the vector store with Qdrant client."""
        if not Config.QDRANT_URL or not Config.QDRANT_API_KEY:
            raise ValueError("QDRANT_URL and QDRANT_API_KEY environment variables must be set")

        self.client = QdrantClient(
            url=Config.QDRANT_URL,
            api_key=Config.QDRANT_API_KEY,
            prefer_grpc=False  # Using REST API for simplicity
        )
        self.collection_name = collection_name

        # Initialize the collection if it doesn't exist
        self._initialize_collection()

    def _initialize_collection(self):
        """Initialize the Qdrant collection with appropriate configuration."""
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection '{self.collection_name}' already exists")
        except:
            # Collection doesn't exist, create it
            logger.info(f"Creating collection '{self.collection_name}'")

            # Get embedding dimension by creating a test embedding
            # For now, we'll use a default dimension; in practice, you'd determine this from your model
            embedding_size = 1024  # Default size for Cohere multilingual-v3.0 model

            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size,
                    distance=models.Distance.COSINE  # Cosine distance for semantic similarity
                )
            )

            logger.info(f"Created collection '{self.collection_name}' with {embedding_size} dimensions")

    @retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(Exception,))
    def store_embeddings(self, embeddings_data: List[Dict[str, Any]], batch_size: int = 64) -> bool:
        """
        Store embeddings with metadata in Qdrant.

        Args:
            embeddings_data: List of dictionaries containing 'embedding' and 'metadata'
            batch_size: Number of points to store in each batch

        Returns:
            True if storage was successful, False otherwise
        """
        if not embeddings_data:
            logger.info("No embeddings to store")
            return True

        points = []
        for data in embeddings_data:
            embedding = data.get('embedding')
            metadata = data.get('metadata', {})
            content = data.get('content', '')

            if not embedding:
                logger.warning(f"Skipping entry with no embedding: {metadata.get('source_url', 'unknown')}")
                continue

            # Create a unique ID for this point
            point_id = str(uuid.uuid4())

            # Prepare the point structure
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    'source_url': metadata.get('source_url', ''),
                    'chapter_title': metadata.get('chapter_title', ''),
                    'section_title': metadata.get('section_title', ''),
                    'chunk_index': metadata.get('chunk_index', 0),
                    'content': content,
                    'content_preview': content[:100] if content else '',  # First 100 chars for preview
                    'token_count': metadata.get('token_count', 0),
                    'created_at': metadata.get('extracted_at', ''),
                    'model_name': metadata.get('model_name', 'cohere-embed-multilingual-v3.0'),
                    'chunk_size': metadata.get('chunk_size', Config.CHUNK_SIZE),
                    'chunk_overlap': metadata.get('chunk_overlap', Config.CHUNK_OVERLAP)
                }
            )
            points.append(point)

        if not points:
            logger.warning("No valid points to store after processing")
            return False

        # Store in batches
        success_count = 0
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]

            try:
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=batch
                )
                success_count += len(batch)
                logger.info(f"Stored batch {i//batch_size + 1}: {len(batch)} points")

            except Exception as e:
                logger.error(f"Error storing batch {i//batch_size + 1}: {str(e)}")
                return False

        logger.info(f"Successfully stored {success_count} points in collection '{self.collection_name}'")
        return True

    @retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(Exception,))
    def search_similar(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar embeddings in the vector database.

        Args:
            query_embedding: The embedding vector to search for similar ones
            top_k: Number of similar results to return

        Returns:
            List of dictionaries containing similar results with metadata
        """
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                with_payload=True
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_result = {
                    'id': result.id,
                    'score': result.score,
                    'payload': result.payload,
                    'content': result.payload.get('content', ''),
                    'source_url': result.payload.get('source_url', ''),
                    'chapter_title': result.payload.get('chapter_title', ''),
                    'section_title': result.payload.get('section_title', ''),
                    'content_preview': result.payload.get('content_preview', '')
                }
                formatted_results.append(formatted_result)

            logger.info(f"Found {len(formatted_results)} similar results")
            return formatted_results

        except Exception as e:
            logger.error(f"Error searching for similar embeddings: {str(e)}")
            return []

    def validate_storage(self, expected_count: int = None) -> Dict[str, Any]:
        """
        Validate that embeddings were stored correctly.

        Args:
            expected_count: Expected number of stored embeddings (optional)

        Returns:
            Dictionary with validation results
        """
        try:
            # Get the count of stored points
            count = self.client.count(collection_name=self.collection_name).count

            validation_result = {
                'total_points': count,
                'expected_count': expected_count,
                'count_matches': count == expected_count if expected_count is not None else None,
                'collection_exists': True
            }

            logger.info(f"Storage validation: {count} points in collection")
            return validation_result

        except Exception as e:
            logger.error(f"Error validating storage: {str(e)}")
            return {
                'total_points': 0,
                'expected_count': expected_count,
                'count_matches': False,
                'collection_exists': False,
                'error': str(e)
            }

    def delete_collection(self) -> bool:
        """
        Delete the entire collection (use with caution!).

        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection '{self.collection_name}'")
            return True
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")
            return False

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.

        Returns:
            Dictionary with collection information
        """
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                'name': info.config.params.vectors.size,
                'vector_size': info.config.params.vectors.size,
                'distance': info.config.params.vectors.distance,
                'point_count': info.points_count
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {'error': str(e)}

    def validate_similarity(self, text1: str, text2: str, embedder) -> Dict[str, float]:
        """
        Validate similarity between two pieces of text by comparing their embeddings.

        Args:
            text1: First text to compare
            text2: Second text to compare
            embedder: Embedder instance to generate embeddings

        Returns:
            Dictionary with similarity metrics
        """
        try:
            # Generate embeddings for both texts
            emb1 = embedder.generate_embedding_for_text(text1)
            emb2 = embedder.generate_embedding_for_text(text2)

            if not emb1 or not emb2:
                logger.error("Could not generate embeddings for similarity validation")
                return {'similarity_score': 0.0, 'error': 'Failed to generate embeddings'}

            # Calculate cosine similarity
            dot_product = sum(a * b for a, b in zip(emb1, emb2))
            magnitude1 = sum(a * a for a in emb1) ** 0.5
            magnitude2 = sum(b * b for b in emb2) ** 0.5

            if magnitude1 == 0 or magnitude2 == 0:
                similarity = 0.0
            else:
                similarity = dot_product / (magnitude1 * magnitude2)

            # Additional metrics
            # Euclidean distance
            euclidean_dist = sum((a - b) ** 2 for a, b in zip(emb1, emb2)) ** 0.5

            result = {
                'similarity_score': similarity,
                'euclidean_distance': euclidean_dist,
                'magnitude_text1': magnitude1,
                'magnitude_text2': magnitude2
            }

            logger.info(f"Similarity validation: {similarity:.4f}")
            return result

        except Exception as e:
            logger.error(f"Error in similarity validation: {str(e)}")
            return {'similarity_score': 0.0, 'error': str(e)}

    def validate_storage_retrieval(self, test_embedding: List[float], top_k: int = 1) -> bool:
        """
        Validate that storage and retrieval work correctly by storing a test embedding
        and then retrieving it.

        Args:
            test_embedding: Embedding to store and retrieve
            top_k: Number of results to retrieve for validation

        Returns:
            True if validation passes, False otherwise
        """
        try:
            # Create a test point
            test_point = PointStruct(
                id="test-validation-point",
                vector=test_embedding,
                payload={
                    'source_url': 'test://validation',
                    'chapter_title': 'Validation Test',
                    'section_title': 'Storage Retrieval Test',
                    'chunk_index': 0,
                    'content': 'This is a test content for validation',
                    'content_preview': 'This is a test content for validation',
                    'token_count': 10,
                    'created_at': 'validation',
                    'model_name': 'test-model'
                }
            )

            # Store the test point
            self.client.upsert(
                collection_name=self.collection_name,
                points=[test_point]
            )

            # Search for the test point using the same embedding
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=test_embedding,
                limit=top_k,
                with_payload=True
            )

            # Check if we got our test point back
            success = any(result.id == "test-validation-point" for result in results)

            # Clean up the test point
            try:
                self.client.delete(
                    collection_name=self.collection_name,
                    points_selector=models.PointIdsList(points=["test-validation-point"])
                )
            except:
                pass  # Ignore cleanup errors

            logger.info(f"Storage retrieval validation: {'PASSED' if success else 'FAILED'}")
            return success

        except Exception as e:
            logger.error(f"Error in storage retrieval validation: {str(e)}")
            return False