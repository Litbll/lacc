from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

    project_name: str = "Low-Altitude Cold-Chain Logistics"
    api_v1_prefix: str = "/api/v1"
    environment: str = "development"
    database_url: str = (
        "mysql+asyncmy://lacc_user:lacc_pass@127.0.0.1:3306/lacc"
    )
    redis_url: str = "redis://127.0.0.1:6379/0"
    secret_key: str = "change-this"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    allowed_origins: list[str] = ["*"]
    timezone: str = "Asia/Shanghai"


settings = Settings()
