"""Process settings. Read them once at startup.

Settings to support
    COLAB_BASE_URL           public origin printed by the Colab notebook.
                             Empty until the notebook is running. No path
                             suffix; the client adds /v1/chat/completions.
    COLAB_API_KEY            optional bearer token for the tunnel.
    COLAB_MODEL              model name sent in the chat request. Default
                             "colab". The notebook may ignore it and serve
                             whatever MODEL_ID it loaded.
    COLAB_TIMEOUT_SECONDS    how long one agent reply may take. Default 120.

get_settings
    Load those values from the environment and, when present, a .env file
    in the working directory. Ignore unknown environment variables so an
    unrelated key cannot crash startup.
"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
        )
    colab_base_url: str = Field(default="")
    colab_api_key: str = Field(default="")
    colab_model: str = Field(default="colab")
    colab_timeout_seconds: int = Field(default=120)


def get_settings() -> Settings:
    return Settings()