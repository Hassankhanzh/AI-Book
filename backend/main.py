#!/usr/bin/env python3
"""
Main entry point for the book embeddings ingestion pipeline.

This script orchestrates the full pipeline:
1. Fetch content from the book website
2. Extract and chunk the content
3. Generate embeddings using Cohere
4. Store embeddings in Qdrant
5. Validate the ingestion process
"""

import argparse
import sys
import os
from datetime import datetime
import logging

# Add the backend directory to the path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from logging_config import setup_logging, get_logger
from content_fetcher import ContentFetcher
from chunker import TextChunker
from embedder import Embedder
from vector_store import VectorStore


def main():
    """Main function to orchestrate the full ingestion pipeline."""
    # Set up logging
    setup_logging()
    logger = get_logger(__name__)

    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Book Embeddings Ingestion Pipeline')
    parser.add_argument('--book-url', type=str, help='Override the book URL from environment')
    parser.add_argument('--chunk-size', type=int, help='Override the chunk size from environment')
    parser.add_argument('--chunk-overlap', type=int, help='Override the chunk overlap from environment')
    parser.add_argument('--dry-run', action='store_true', help='Run pipeline without storing vectors')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')

    args = parser.parse_args()

    # Configure based on arguments or environment
    if args.book_url:
        Config.BOOK_BASE_URL = args.book_url
    if args.chunk_size:
        Config.CHUNK_SIZE = args.chunk_size
    if args.chunk_overlap:
        Config.CHUNK_OVERLAP = args.chunk_overlap
    if args.verbose:
        Config.LOG_LEVEL = 'DEBUG'

    # Validate configuration
    try:
        Config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration validation failed: {str(e)}")
        return 1

    logger.info(f"Starting ingestion pipeline for: {Config.BOOK_BASE_URL}")

    try:
        # Step 1: Fetch all book content
        logger.info("Step 1: Fetching book content...")
        fetcher = ContentFetcher()
        all_content = fetcher.fetch_all_book_content()

        if not all_content:
            logger.error("No content fetched from the book website")
            return 1

        logger.info(f"Fetched content from {len(all_content)} pages")

        # Step 2: Process each content chunk
        logger.info("Step 2: Processing and chunking content...")
        chunker = TextChunker(chunk_size=Config.CHUNK_SIZE, chunk_overlap=Config.CHUNK_OVERLAP)
        all_chunks = []

        for i, content_data in enumerate(all_content):
            logger.info(f"Processing content {i+1}/{len(all_content)}")

            content = content_data['content']
            metadata = content_data['metadata']
            metadata['processed_at'] = datetime.now().isoformat()

            # Chunk the content
            chunks = chunker.chunk_with_semantic_boundaries(content, metadata)
            all_chunks.extend(chunks)

        logger.info(f"Created {len(all_chunks)} text chunks")

        if not all_chunks:
            logger.error("No chunks created from the content")
            return 1

        # Step 3: Generate embeddings
        logger.info("Step 3: Generating embeddings...")
        embedder = Embedder()
        chunks_with_embeddings = embedder.batch_generate_with_metadata(all_chunks)

        # Validate embeddings
        embeddings = [chunk['embedding'] for chunk in chunks_with_embeddings if chunk['embedding'] is not None]
        if not embeddings:
            logger.error("No valid embeddings generated")
            return 1

        logger.info(f"Generated embeddings for {len(embeddings)} chunks")

        # Step 4: Store in vector database (unless dry run)
        if not args.dry_run:
            logger.info("Step 4: Storing embeddings in vector database...")
            vector_store = VectorStore()
            storage_success = vector_store.store_embeddings(chunks_with_embeddings)

            if not storage_success:
                logger.error("Failed to store embeddings in vector database")
                return 1

            # Validate storage
            validation_result = vector_store.validate_storage(len(chunks_with_embeddings))
            logger.info(f"Storage validation: {validation_result}")
        else:
            logger.info("Step 4: Skipping storage (dry run mode)")

        # Step 5: Validation and reporting
        logger.info("Step 5: Running validation checks...")

        # Similarity validation on related chunks
        if len(chunks_with_embeddings) >= 2:
            # Check similarity between consecutive chunks (should be somewhat similar due to overlap)
            consecutive_similarities = []

            for i in range(min(5, len(chunks_with_embeddings) - 1)):  # Check first 5 pairs
                chunk1 = chunks_with_embeddings[i]
                chunk2 = chunks_with_embeddings[i + 1]

                if not args.dry_run:
                    similarity_result = vector_store.validate_similarity(
                        chunk1['content'][:100],
                        chunk2['content'][:100],
                        embedder
                    )

                    consecutive_similarities.append(similarity_result['similarity_score'])
                    logger.debug(f"Similarity between chunks {i} and {i+1}: {similarity_result['similarity_score']:.4f}")

            if consecutive_similarities:
                avg_consecutive_similarity = sum(consecutive_similarities) / len(consecutive_similarities)
                logger.info(f"Average similarity between consecutive chunks: {avg_consecutive_similarity:.4f}")

            # Also test a sample unrelated comparison
            if len(chunks_with_embeddings) > 10:  # Only if we have enough chunks
                if not args.dry_run:
                    # Compare first chunk with one from the middle
                    middle_idx = len(chunks_with_embeddings) // 2
                    unrelated_result = vector_store.validate_similarity(
                        chunks_with_embeddings[0]['content'][:100],
                        chunks_with_embeddings[middle_idx]['content'][:100],
                        embedder
                    )
                    logger.info(f"Similarity between first and middle chunk: {unrelated_result['similarity_score']:.4f}")

            if not args.dry_run:
                # Test with the vector store if not in dry run mode
                sample_text1 = chunks_with_embeddings[0]['content'][:100]
                sample_text2 = chunks_with_embeddings[1]['content'][:100] if len(chunks_with_embeddings) > 1 else sample_text1

                similarity_result = vector_store.validate_similarity(sample_text1, sample_text2, embedder)
                logger.info(f"Sample similarity validation: {similarity_result}")

        logger.info("Pipeline completed successfully!")
        logger.info(f"Processed {len(all_content)} pages into {len(chunks_with_embeddings)} chunks with embeddings")

        # Report summary
        print("\n" + "="*60)
        print("INGESTION PIPELINE SUMMARY")
        print("="*60)
        print(f"Pages processed: {len(all_content)}")
        print(f"Text chunks created: {len(all_chunks)}")
        print(f"Chunks with embeddings: {len(chunks_with_embeddings)}")
        print(f"Embedding dimension: {len(embeddings[0]) if embeddings else 0}")
        print(f"Book URL: {Config.BOOK_BASE_URL}")
        print(f"Chunk size: {Config.CHUNK_SIZE}")
        print(f"Chunk overlap: {Config.CHUNK_OVERLAP}")
        print(f"Dry run mode: {args.dry_run}")
        print("="*60)

        return 0

    except Exception as e:
        logger.error(f"Pipeline failed with error: {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())