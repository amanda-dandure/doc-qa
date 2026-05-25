from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    claude_model: str = "claude-haiku-4-5-20251001"
    chunk_size: int = 500
    chunk_overlap: int = 50
    max_results: int = 5
    upload_dir: str = "uploads"
    chroma_dir: str = "chroma_db"

    model_config = {"env_file": ".env"}


settings = Settings()
