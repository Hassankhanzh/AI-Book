import logging
import sys
from config import Config

def setup_logging():
    """
    Set up logging configuration for the application.
    """
    # Create a custom formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create a handler that writes to stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    # Get the root logger
    root_logger = logging.getLogger()

    # Clear any existing handlers
    root_logger.handlers.clear()

    # Set the level from config
    level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
    root_logger.setLevel(level)

    # Add the handler
    root_logger.addHandler(handler)

    # Also configure the root logger to propagate messages
    root_logger.propagate = False

    # Additional loggers for specific modules can be configured here
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the specified name, configured with the application's settings.

    Args:
        name: Name of the logger

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    return logger