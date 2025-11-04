"""Configuration management for Langfuse Demo."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Config:
    """Configuration class for managing environment variables."""

    # Langfuse Configuration
    LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY")
    LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY")
    LANGFUSE_BASE_URL = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")

    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    @classmethod
    def validate(cls) -> tuple[bool, list[str]]:
        """Validate that all required environment variables are set.

        Returns:
            Tuple of (is_valid, missing_vars) where is_valid is True if all
            required vars are set, and missing_vars is a list of missing variable names.
        """
        required_vars = {
            "LANGFUSE_PUBLIC_KEY": cls.LANGFUSE_PUBLIC_KEY,
            "LANGFUSE_SECRET_KEY": cls.LANGFUSE_SECRET_KEY,
            "OPENAI_API_KEY": cls.OPENAI_API_KEY,
        }

        missing = [name for name, value in required_vars.items() if not value]
        return len(missing) == 0, missing

    @classmethod
    def set_environment_variables(cls):
        """Set environment variables for libraries that read from os.environ."""
        if cls.LANGFUSE_PUBLIC_KEY:
            os.environ["LANGFUSE_PUBLIC_KEY"] = cls.LANGFUSE_PUBLIC_KEY
        if cls.LANGFUSE_SECRET_KEY:
            os.environ["LANGFUSE_SECRET_KEY"] = cls.LANGFUSE_SECRET_KEY
        if cls.LANGFUSE_BASE_URL:
            os.environ["LANGFUSE_BASE_URL"] = cls.LANGFUSE_BASE_URL
        if cls.OPENAI_API_KEY:
            os.environ["OPENAI_API_KEY"] = cls.OPENAI_API_KEY
