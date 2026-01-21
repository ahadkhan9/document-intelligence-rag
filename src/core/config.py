"""
Application Configuration Management

Loads and manages all configuration settings from environment variables.
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment"""

    # Azure AI Search
    azure_search_endpoint: str
    azure_search_key: str
    azure_search_index: str = "documents"
    azure_search_api_version: str = "2023-11-01"

    # Azure OpenAI
    azure_openai_endpoint: str
    azure_openai_key: str
    azure_openai_api_version: str = "2024-02-01"
    embedding_deployment: str = "text-embedding-ada-002"
    gpt_deployment: str = "gpt-4"
    gpt_model: str = "gpt-4"

    # Document Processing
    chunk_size: int = 256
    chunk_overlap: int = 50
    max_chunks_per_document: int = 1000
    supported_formats: str = "pdf,docx,txt,html,md"

    # Retrieval
    top_k_results: int = 5
    similarity_threshold: float = 0.75
    rerank_top_k: int = 20
    hybrid_search_weight_vector: float = 0.7
    hybrid_search_weight_keyword: float = 0.3

    # Generation
    max_tokens: int = 1000
    temperature: float = 0.3
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0

    # API
    api_version: str = "v1"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"

    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Storage
    upload_dir: str = "./data/uploads"
    processed_dir: str = "./data/processed"
    max_upload_size_mb: int = 50

    # Caching
    enable_cache: bool = True
    cache_ttl_seconds: int = 3600

    # Monitoring
    enable_telemetry: bool = True
    application_insights_key: str = ""

    @property
    def supported_formats_list(self) -> List[str]:
        """Get list of supported file formats"""
        return self.supported_formats.split(",")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
