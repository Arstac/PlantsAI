from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # OpenAI
    OPENAI_API_KEY: str

    # Database
    DATABASE_URL: str = "sqlite:///./plants.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # DigitalOcean Spaces
    DO_SPACES_KEY: str
    DO_SPACES_SECRET: str
    DO_SPACES_REGION: str = "nyc3"
    DO_SPACES_BUCKET: str
    DO_SPACES_ENDPOINT: str = "https://nyc3.digitaloceanspaces.com"

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Application Settings
    CONFIDENCE_THRESHOLD: float = 0.5
    RETENTION_DAYS: int = 365
    MAX_IMAGE_SIZE_MB: int = 20
    MAX_IMAGES_PER_DIAGNOSTIC: int = 3

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Environment
    ENVIRONMENT: str = "development"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert comma-separated origins to list"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
