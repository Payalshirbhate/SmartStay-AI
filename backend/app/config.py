from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    LLM_BASE_URL: str
    LLM_API_KEY: str
    LLM_MODEL: str
    EMBEDDING_MODEL: str
    LLM_TEMPERATURE: float = 0.2

    DATABASE_URL: str
    
    model_config = SettingsConfigDict(
        env_file=".env"
    )


settings = Settings()