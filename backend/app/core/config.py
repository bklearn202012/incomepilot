from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "IncomePilot"
    database_url: str = "mysql+pymysql://root:root@localhost:3306/incomepilot"
    market_data_provider: str = "mock"
    demo_mode: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
