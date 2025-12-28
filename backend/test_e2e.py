#!/usr/bin/env python3
"""
End-to-end test for the book embeddings ingestion pipeline.
"""

import subprocess
import sys
import os
from unittest.mock import patch, MagicMock


def test_end_to_end_pipeline():
    """
    Test the end-to-end pipeline functionality.

    This test runs the main pipeline and verifies that it executes without errors.
    """
    print("Testing end-to-end pipeline functionality...")

    # Since the full pipeline requires actual API keys and network access,
    # we'll run it in dry-run mode to test the flow without external dependencies
    try:
        # Add the backend directory to Python path
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, backend_dir)

        # Import and run the main function with mocked dependencies where possible
        from main import main
        import sys
        from io import StringIO

        # Temporarily replace sys.argv to simulate command line arguments
        original_argv = sys.argv[:]
        sys.argv = ['main.py', '--dry-run', '--book-url', 'https://example.com', '--chunk-size', '100']

        # Capture stdout to verify the summary is printed
        original_stdout = sys.stdout
        captured_output = StringIO()
        sys.stdout = captured_output

        try:
            # Run the main function
            exit_code = main()

            # Restore stdout
            sys.stdout = original_stdout

            # Check if the function ran without errors
            if exit_code == 0:
                print("✓ Pipeline executed successfully in dry-run mode")

                # Verify that the summary was printed
                output = captured_output.getvalue()
                if "INGESTION PIPELINE SUMMARY" in output:
                    print("✓ Summary report was generated")
                    return True
                else:
                    print("✗ Summary report was not generated")
                    return False
            else:
                print(f"✗ Pipeline failed with exit code: {exit_code}")
                return False
        finally:
            # Restore original stdout and sys.argv
            sys.stdout = original_stdout
            sys.argv = original_argv

    except Exception as e:
        print(f"✗ Error running end-to-end test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_pipeline_with_mocked_dependencies():
    """
    Test pipeline with mocked external dependencies.
    """
    print("\nTesting pipeline with mocked dependencies...")

    try:
        with patch('content_fetcher.ContentFetcher.fetch_all_book_content') as mock_fetcher, \
             patch('embedder.Embedder.batch_generate_with_metadata') as mock_embedder, \
             patch('vector_store.VectorStore') as mock_vector_store:

            # Mock return values
            mock_fetcher.return_value = [
                {
                    'content': 'This is a test content for the pipeline. It should be chunked properly.',
                    'metadata': {
                        'source_url': 'https://example.com/test',
                        'chapter_title': 'Test Chapter',
                        'section_title': 'Test Section',
                        'chunk_index': 0
                    }
                }
            ]

            mock_embedder.return_value = [
                {
                    'content': 'This is a test content for the pipeline.',
                    'metadata': {'source_url': 'https://example.com/test'},
                    'embedding': [0.1, 0.2, 0.3] * 100  # 300-dimensional embedding
                }
            ]

            # Mock vector store methods
            mock_store_instance = MagicMock()
            mock_store_instance.store_embeddings.return_value = True
            mock_store_instance.validate_storage.return_value = {'total_points': 1, 'expected_count': 1, 'count_matches': True}
            mock_store_instance.validate_similarity.return_value = {'similarity_score': 0.85}
            mock_vector_store.return_value = mock_store_instance

            # Now run the main function
            from main import main
            import sys
            from io import StringIO

            original_argv = sys.argv[:]
            sys.argv = ['main.py', '--book-url', 'https://example.com', '--chunk-size', '50']

            original_stdout = sys.stdout
            captured_output = StringIO()
            sys.stdout = captured_output

            try:
                exit_code = main()

                sys.stdout = original_stdout

                if exit_code == 0:
                    print("✓ Pipeline executed successfully with mocked dependencies")
                    output = captured_output.getvalue()
                    if "INGESTION PIPELINE SUMMARY" in output:
                        print("✓ Summary report was generated with mocked dependencies")
                        return True
                    else:
                        print("✗ Summary report was not generated with mocked dependencies")
                        return False
                else:
                    print(f"✗ Pipeline failed with mocked dependencies, exit code: {exit_code}")
                    return False
            finally:
                sys.stdout = original_stdout
                sys.argv = original_argv

    except Exception as e:
        print(f"✗ Error in mocked pipeline test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def run_e2e_tests():
    """Run all end-to-end tests."""
    print("Running end-to-end pipeline tests...\n")

    test_results = []

    # Test 1: Basic dry-run execution
    result1 = test_end_to_end_pipeline()
    test_results.append(("Dry-run execution", result1))

    # Test 2: Mocked dependencies execution
    result2 = test_pipeline_with_mocked_dependencies()
    test_results.append(("Mocked dependencies execution", result2))

    # Print results
    print("\n" + "="*60)
    print("END-TO-END TEST RESULTS")
    print("="*60)

    all_passed = True
    for test_name, passed in test_results:
        status = "PASS" if passed else "FAIL"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False

    print("="*60)
    if all_passed:
        print("All end-to-end tests passed! ✓")
    else:
        print("Some end-to-end tests failed! ✗")

    return all_passed


if __name__ == "__main__":
    success = run_e2e_tests()
    exit(0 if success else 1)