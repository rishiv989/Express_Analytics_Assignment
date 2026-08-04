from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_provider: Literal["groq", "openai"] = Field(default="groq", alias="LLM_PROVIDER")
    llm_model: str | None = Field(default=None, alias="LLM_MODEL")
    groq_api_key: str | None = Field(default=None, alias="GROQ_API_KEY")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    chroma_path: str = Field(default="./data/chroma", alias="CHROMA_PATH")
    collection_name: str = Field(default="tech_docs", alias="COLLECTION_NAME")
    top_k: int = Field(default=6, alias="TOP_K")
    max_retries: int = Field(default=2, alias="MAX_RETRIES")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def active_api_key(self) -> str | None:
        if self.llm_provider == "openai":
            return self.openai_api_key
        return self.groq_api_key

    @property
    def active_model(self) -> str:
        if self.llm_model:
            return self.llm_model
        if self.llm_provider == "openai":
            return "gpt-4o-mini"
        return "llama-3.1-8b-instant"


@lru_cache
def get_settings() -> Settings:
    return Settings()
