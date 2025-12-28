import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class to handle environment variables and settings."""

    # API Configuration
    COHERE_API_KEY = os.getenv('COHERE_API_KEY')
    QDRANT_URL = os.getenv('QDRANT_URL')
    QDRANT_API_KEY = os.getenv('QDRANT_API_KEY')

    # Book Configuration
    BOOK_BASE_URL = os.getenv('BOOK_BASE_URL', 'https://your-book-site.com')
    SITEMAP_URL = os.getenv('SITEMAP_URL', f"{BOOK_BASE_URL}/sitemap.xml")

    # Processing Configuration
    CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '300'))
    CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '50'))

    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    @classmethod
    def validate(cls):
        """Validate that required configuration values are present."""
        required_vars = ['COHERE_API_KEY', 'QDRANT_URL', 'QDRANT_API_KEY', 'BOOK_BASE_URL']
        missing_vars = []

        for var in required_vars:
            value = getattr(cls, var)
            if not value or value.startswith('your-'):
                missing_vars.append(var)

        if missing_vars:
            raise ValueError(f"Missing or invalid configuration values: {', '.join(missing_vars)}")

        return True