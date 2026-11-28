from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/postgres"
    jwt_secret: str = "dev-only-change-me"
    jwt_expire_hours: int = 12
    ad_host: str = "127.0.0.1"
    ad_port: int = 389
    ad_domain: str = "csi"
    ad_base_dn: str = ""
    upload_dir: str = "./data/selfies"
    gps_accuracy_max_meters: float = 50
    timezone: str = "Asia/Jakarta"
    cors_origins: str = "*"


settings = Settings()
