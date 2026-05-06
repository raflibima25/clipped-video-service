"""Configuration management for the clipped video service."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Gemini API Configuration
    gemini_api_key: str
    gemini_model: str = "gemini-1.5-flash"

    # Processing Configuration
    min_clip_duration: int = 30  # seconds
    max_clip_duration: int = 120  # seconds
    max_clips: int = 5

    # Directory Configuration
    output_dir: Path = Path("./output")
    downloads_dir: Path = Path("./downloads")
    temp_dir: Path = Path("./temp")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.downloads_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
