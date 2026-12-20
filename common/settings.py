from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class DbSettings(BaseSettings):
    DATABASE: str
    USER: str
    PASSWORD: str
    HOST: str = "localhost"
    PORT: int = 5432

    model_config = SettingsConfigDict(env_file=ENV_FILE,
                                      env_file_encoding="utf-8",
                                      env_prefix="DB_",
                                      extra="ignore")

    @property
    def connection_string(self) -> str:
        return (f"postgresql+psycopg2://{self.USER}:{self.PASSWORD}"
                f"@{self.HOST}:{self.PORT}/{self.DATABASE}")


@lru_cache
def get_db_settings() -> DbSettings:
    return DbSettings()


class JwtSettings(BaseSettings):
    SECRET: str
    ALGORITHM: str = "HS256"
    EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=ENV_FILE,
                                      env_file_encoding="utf-8",
                                      env_prefix="JWT_",
                                      extra="ignore")


@lru_cache
def get_jwt_settings() -> JwtSettings:
    return JwtSettings()