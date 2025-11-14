import os
import logging
from urllib.parse import urlparse
import validators

def setup_logging(log_file="logs/scraper.log"):
    """
    Set up logging configuration.
    
    Args:
        log_file (str): Path to the log file
    """
    create_directory(os.path.dirname(log_file))
    
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def create_directory(directory):
    """
    Create a directory if it doesn't exist.
    
    Args:
        directory (str): Path to the directory
    """
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
        logging.getLogger(__name__).info(f"Created directory: {directory}")

def validate_url(url):
    """
    Validate if the provided string is a valid URL.
    
    Args:
        url (str): URL to validate
    
    Returns:
        bool: True if valid, False otherwise
    """
    return validators.url(url) is True