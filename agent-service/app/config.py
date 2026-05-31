from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # API key — set to "ollama" or any non-empty string if using Ollama (no real key needed)
    openai_api_key: str = "no-key-needed"
    serper_api_key: str
    backend_callback_url: str = "http://localhost:8080"

    # Model name — examples:
    #   OpenAI direct : gpt-4o
    #   Azure OpenAI  : azure/gpt-4o
    #   Ollama (local): ollama/llama3   (or ollama/mistral, etc.)
    openai_model: str = "gpt-4o"

    # Optional custom API base URL
    #   Azure OpenAI  : https://<resource>.openai.azure.com
    #   Ollama        : http://host.docker.internal:11434
    #   Leave empty for standard api.openai.com
    openai_api_base: Optional[str] = None

    # Azure OpenAI API version (required for Azure, e.g. "2024-02-15-preview")
    azure_api_version: Optional[str] = None


settings = Settings()
