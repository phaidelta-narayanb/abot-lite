import logging
import logging.config
import yaml
from pathlib import Path
from abot_webapp.config import settings


def setup_logging() -> logging.Logger:
    """
    Initialize logging configuration from logging.yml
    Creates log directories and returns main app logger
    """
    # Ensure log directory exists (Docker might not create it)
    settings.log_dir.mkdir(exist_ok=True)

    # Try to load logging config from YAML file
    config_path = Path("logging.yml")  # Look in project root
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                config = yaml.safe_load(f)
            logging.config.dictConfig(config)  # Apply YAML configuration
        except Exception as e:
            # Fallback to basic config if YAML loading fails
            print(f"Failed to load logging config: {e}")
            _setup_fallback_logging()
    else:
        # No logging.yml found, use basic configuration
        _setup_fallback_logging()

    # Return the main application logger
    return logging.getLogger("abot")


def _setup_fallback_logging():
    """Basic logging setup when YAML config fails or doesn't exist"""
    logging.basicConfig(
        level=getattr(
            logging, settings.log_level.upper()
        ),  # Convert string to logging level
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.FileHandler(settings.log_dir / "app.log"),  # File output
        ],
    )
