import yaml
import os
import logging

def load_config(config_path="config/config.yaml"):
    """
    Load configuration from a YAML file.
    
    Args:
        config_path (str): Path to the config file
    
    Returns:
        dict: Configuration dictionary
    """
    logger = logging.getLogger(__name__)
    
    try:
        if not os.path.exists(config_path):
            logger.error(f"Config file not found at {config_path}")
            raise FileNotFoundError(f"Config file not found at {config_path}")
        
        with open(config_path, "r") as file:
            config = yaml.safe_load(file)
            logger.info("Configuration loaded successfully")
            return config
    
    except Exception as e:
        logger.error(f"Error loading config: {str(e)}")
        raise