import re
from typing import List, Dict, Any
from config import Config

class TextChunker:
    """
    Class to handle text chunking with configurable size and overlap.
    """

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Initialize the chunker with configurable parameters.

        Args:
            chunk_size: Size of each chunk in tokens (default from config)
            chunk_overlap: Number of overlapping tokens between chunks (default from config)
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP

    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks of specified size with overlap.

        Args:
            text: The text to chunk
            metadata: Metadata to associate with each chunk

        Returns:
            List of dictionaries containing chunk content and metadata
        """
        if not text:
            return []

        # Simple tokenization based on words
        # In a real implementation, we might use a more sophisticated tokenizer
        words = text.split()

        # Approximate token count based on words (1 word ≈ 1 token for this implementation)
        # For more accurate tokenization, we could use tiktoken or similar
        chunks = []
        start_idx = 0

        while start_idx < len(words):
            # Determine the end index for this chunk
            end_idx = start_idx + self.chunk_size

            # Get the words for this chunk
            chunk_words = words[start_idx:end_idx]

            # Create the chunk content
            chunk_content = ' '.join(chunk_words)

            # Create chunk with metadata
            chunk = {
                'content': chunk_content,
                'source_content_length': len(text),
                'token_count': len(chunk_words),
                'chunk_index': len(chunks),
                'metadata': metadata or {}
            }

            # Add specific metadata fields
            if metadata:
                chunk['metadata'].update({
                    'chunk_index': len(chunks),
                    'total_chunks': 0,  # Will be updated later
                    'chunk_size': self.chunk_size,
                    'chunk_overlap': self.chunk_overlap
                })
            else:
                chunk['metadata'] = {
                    'chunk_index': len(chunks),
                    'total_chunks': 0,  # Will be updated later
                    'chunk_size': self.chunk_size,
                    'chunk_overlap': self.chunk_overlap
                }

            chunks.append(chunk)

            # Move start index to create overlap
            # If overlap would exceed the end, just move to the next non-overlapping position
            if start_idx + self.chunk_size > len(words):
                break

            # Calculate next start position with overlap
            next_start = start_idx + self.chunk_size - self.chunk_overlap
            start_idx = max(next_start, start_idx + 1)  # Ensure we move forward at least 1 word

        # Update total_chunks in metadata
        for i, chunk in enumerate(chunks):
            chunk['metadata']['total_chunks'] = len(chunks)
            chunk['metadata']['chunk_index'] = i

        return chunks

    def chunk_with_semantic_boundaries(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks trying to respect semantic boundaries (sentences, paragraphs).

        Args:
            text: The text to chunk
            metadata: Metadata to associate with each chunk

        Returns:
            List of dictionaries containing chunk content and metadata
        """
        if not text:
            return []

        # Split text into potential chunks based on paragraph boundaries first
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        # Further split paragraphs that are too large
        sentence_chunks = []

        for paragraph in paragraphs:
            if self._estimate_token_count(paragraph) <= self.chunk_size:
                sentence_chunks.append(paragraph)
            else:
                # Split paragraph by sentences
                sentences = re.split(r'[.!?]+\s+', paragraph)
                current_chunk = ""

                for sentence in sentences:
                    test_chunk = current_chunk + " " + sentence if current_chunk else sentence

                    if self._estimate_token_count(test_chunk) <= self.chunk_size:
                        current_chunk = test_chunk
                    else:
                        if current_chunk:
                            sentence_chunks.append(current_chunk.strip())
                        current_chunk = sentence

                if current_chunk:
                    sentence_chunks.append(current_chunk.strip())

        # Now combine sentences into appropriately sized chunks
        chunks = []
        current_chunk = ""
        current_start_idx = 0

        for i, sentence in enumerate(sentence_chunks):
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence

            if self._estimate_token_count(test_chunk) <= self.chunk_size:
                current_chunk = test_chunk
            else:
                # Current chunk is full, save it
                if current_chunk:
                    chunk = self._create_chunk(current_chunk, metadata, len(chunks))
                    chunks.append(chunk)

                # Try to start a new chunk with the current sentence
                # If the sentence itself is too long, we'll need to split it by words
                if self._estimate_token_count(sentence) > self.chunk_size:
                    # Split this sentence by words
                    word_chunks = self._chunk_by_words(sentence, metadata, len(chunks))
                    chunks.extend(word_chunks)
                else:
                    current_chunk = sentence

        # Add the final chunk if there's content left
        if current_chunk:
            chunk = self._create_chunk(current_chunk, metadata, len(chunks))
            chunks.append(chunk)

        # Update total_chunks in metadata
        for i, chunk in enumerate(chunks):
            chunk['metadata']['total_chunks'] = len(chunks)
            chunk['metadata']['chunk_index'] = i

        return chunks

    def _estimate_token_count(self, text: str) -> int:
        """
        Estimate the number of tokens in the text (simplified approach).

        Args:
            text: Text to estimate tokens for

        Returns:
            Estimated number of tokens
        """
        # Simple estimation: split by whitespace
        # In a real implementation, we might use tiktoken for exact token counts
        return len(text.split())

    def _create_chunk(self, content: str, metadata: Dict[str, Any], chunk_index: int) -> Dict[str, Any]:
        """
        Create a chunk dictionary with content and metadata.

        Args:
            content: Content of the chunk
            metadata: Original metadata
            chunk_index: Index of this chunk

        Returns:
            Chunk dictionary
        """
        chunk = {
            'content': content.strip(),
            'source_content_length': len(content),
            'token_count': self._estimate_token_count(content),
            'metadata': metadata.copy() if metadata else {}
        }

        # Update chunk-specific metadata
        chunk['metadata'].update({
            'chunk_index': chunk_index,
            'total_chunks': 0,  # Will be updated later
            'chunk_size': self.chunk_size,
            'chunk_overlap': self.chunk_overlap
        })

        return chunk

    def _chunk_by_words(self, text: str, metadata: Dict[str, Any], start_index: int) -> List[Dict[str, Any]]:
        """
        Split text by words when it exceeds the chunk size.

        Args:
            text: Text to chunk by words
            metadata: Original metadata
            start_index: Starting index for chunk numbering

        Returns:
            List of chunk dictionaries
        """
        words = text.split()
        chunks = []
        current_start = 0

        while current_start < len(words):
            current_end = current_start + self.chunk_size
            chunk_words = words[current_start:current_end]
            chunk_content = ' '.join(chunk_words)

            chunk = self._create_chunk(chunk_content, metadata, start_index + len(chunks))
            chunks.append(chunk)

            current_start = current_end

        return chunks

    def validate_chunk(self, chunk: Dict[str, Any]) -> bool:
        """
        Validate that a chunk meets requirements.

        Args:
            chunk: Chunk to validate

        Returns:
            True if chunk is valid, False otherwise
        """
        if not chunk.get('content'):
            return False

        token_count = chunk.get('token_count', 0)
        if token_count > self.chunk_size * 1.1:  # Allow 10% tolerance
            return False

        return True