from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Application
    app_name: str = "DocumentGuideReview"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: Literal["development", "staging", "production"] = "development"
    
    # API
    api_v1_prefix: str = "/api/v1"
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/docreview",
        description="PostgreSQL connection string"
    )
    
    # Storage (로컬 저장소)
    storage_path: Path = Field(
        default=Path("./storage"),
        description="Local storage path for documents"
    )
    upload_path: Path = Field(default=Path("./storage/uploads"))
    markdown_path: Path = Field(default=Path("./storage/markdown"))
    converted_path: Path = Field(default=Path("./storage/converted"))
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # RabbitMQ
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    
    # OpenSearch (VectorDB)
    opensearch_host: str = "localhost"
    opensearch_port: int = 9200
    opensearch_user: str = "admin"
    opensearch_password: str = "admin"
    
    # AI/ML Settings
    # bge-m3: HuggingFace에서 로컬 다운로드
    embedding_model_name: str = "BAAI/bge-m3"
    embedding_cache_dir: Path = Field(default=Path("./models/bge-m3"))
    
    # GPT-OSS-120B API
    llm_api_base_url: str = Field(
        default="https://api.example.com/v1",
        description="GPT-OSS-120B API base URL"
    )
    llm_api_key: str = Field(
        default="",
        description="GPT-OSS-120B API key"
    )
    llm_model_name: str = "gpt-oss-120b"
    
    # Embedding Thresholds
    pattern_similarity_threshold: float = 0.8
    code_mapping_similarity_threshold: float = 0.9
    forbidden_expression_similarity_threshold: float = 0.7
    
    # Auth
    secret_key: str = Field(
        default="your-super-secret-key-change-in-production",
        description="JWT secret key"
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # File Upload
    max_upload_size_mb: int = 100
    allowed_extensions: list[str] = [".pdf", ".docx"]
    
    def ensure_storage_dirs(self) -> None:
        """Ensure all storage directories exist."""
        for path in [self.upload_path, self.markdown_path, self.converted_path, self.embedding_cache_dir]:
            path.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    settings = Settings()
    settings.ensure_storage_dirs()
    return settings
