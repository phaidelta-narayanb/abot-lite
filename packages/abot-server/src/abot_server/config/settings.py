from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List


class Settings(BaseSettings):
    """Application settings - reads from .env files and environment variables"""

    # App configuration
    app_name: str = "Abot"
    debug: bool = False  # Development mode - more verbose errors

    # API server settings
    api_host: str = "0.0.0.0"  # Bind to all interfaces for Docker
    api_port: int = 8000
    api_base_url: str = "http://localhost:8000"  # For UI to call API

    # File upload limits and validation
    max_file_size: int = 50 * 1024 * 1024  # 50MB in bytes
    allowed_extensions: List[str] = [".xlsx", ".xls", ".csv"]  # Only Excel/CSV
    upload_dir: Path = Path("uploads")  # Where uploaded files are stored

    # Logging configuration
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR
    log_dir: Path = Path("logs")  # Where log files are written

    # Security (change in production!)
    secret_key: str = "change-me-in-env-local"  # For JWT tokens, sessions

    # Feature toggles - easy way to enable/disable features
    enable_file_cache: bool = True  # Cache processed files
    enable_detailed_logging: bool = True  # Extra debug info

    class Config:
        """Pydantic config - tells it where to find settings"""

        env_file = [".env", ".env.local"]  # Load .env first, then .env.local overrides
        env_file_encoding = "utf-8"


# Global settings instance - import this in other modules
settings = Settings()
