from .settings import settings
from .logging_config import setup_logging

# Initialize logging when config module is imported
logger = setup_logging()

# Export commonly used items
__all__ = ["settings", "logger", "setup_logging"]
