from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GROQ_API_KEY: str
    PINECONE_API_KEY: str
    PINECONE_INDEX_NAME: str
    PINECONE_ENVIRONMENT: str
    EMBEDDING_MODEL: str
    LOG_LEVEL: str = "DEBUG"

    class Config:
        env_file = ".env"


settings = Settings()