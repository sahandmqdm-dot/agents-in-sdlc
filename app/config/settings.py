from pydantic import BaseSettings, AnyHttpUrl, Field

class Settings(BaseSettings):
    coingecko_base_url: AnyHttpUrl = Field("https://api.coingecko.com/api/v3", env="COINGECKO_BASE_URL")
    api_timeout: int = Field(10, env="API_TIMEOUT")
    api_retries: int = Field(3, env="API_RETRIES")
    api_backoff_factor: float = Field(0.5, env="API_BACKOFF_FACTOR")
    log_level: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
