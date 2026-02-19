from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    project_name: str = "Low-Altitude Cold-Chain Logistics"
    api_v1_prefix: str = "/api/v1"
    environment: str = "development"
    database_url: str = (
        "mysql+asyncmy://root:1234@127.0.0.1:3306/yszc"
    )
    redis_url: str = "redis://127.0.0.1:6379/0"
    secret_key: str = "change-this"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    allowed_origins: list[str] = ["*"]
    timezone: str = "Asia/Shanghai"

                            
    minio_endpoint: str = "http://localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin123"
    minio_secure: bool = False
    minio_public_bucket: str = "lacc-public"
    minio_private_bucket: str = "lacc-private"
                            
    minio_public_base_url: str = "http://localhost:9000"

    auto_dispatch_enabled: bool = True
    auto_dispatch_interval_sec: int = 15
    auto_dispatch_batch: int = 8

    flight_simulation_enabled: bool = True
    flight_simulation_interval_sec: int = 5
    flight_simulation_speed_mps: float = 12.0
    flight_simulation_altitude_m: float = 120.0

    # DJI Cloud API Integration
    dji_app_id: str = "179184"
    dji_app_key: str = "ca83708de5a6aa41251f54b614c9811"
    dji_api_license: str = "KlAKplPxIIydEpZuy38OGTdpMUc6zMe9B1C2QgyNjAsXVKc2fqrYHtOryJynNW27A4EiQfgdbSrQfGVCYa5u+6Daop3Ny0kIi0dWfZO5PopOBnS0vNwh0fARJL6UQcgRnFSRy4yGSE0x+8DLCLeNTOBTCXPLNHfGW4QHXGueSR8="
    dji_api_endpoint: str = "https://uav-api.dji.com"

    @field_validator("database_url")
    @classmethod
    def _ensure_mysql_charset(cls, value: str) -> str:
        if not value or not value.startswith("mysql"):
            return value
        parts = urlsplit(value)
        query = dict(parse_qsl(parts.query, keep_blank_values=True))
        if "charset" not in query:
            query["charset"] = "utf8mb4"
            parts = parts._replace(query=urlencode(query))
            return urlunsplit(parts)
        return value


settings = Settings()
