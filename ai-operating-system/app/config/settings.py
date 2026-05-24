from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Operating System"
    environment: str = "development"
    api_token: str = Field(default="change-me", validation_alias="API_TOKEN")
    secret_key: str = Field(default="change-me", validation_alias="SECRET_KEY")
    database_url: str = Field(default="sqlite+aiosqlite:///./aios.db", validation_alias="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias="REDIS_URL")
    ollama_model: str = Field(default="phi3:mini", validation_alias="OLLAMA_MODEL")
    ollama_base_url: str = Field(default="http://localhost:11434", validation_alias="OLLAMA_BASE_URL")
    chroma_path: str = Field(default="./data/chroma", validation_alias="CHROMA_PATH")
    allowed_apps: str = Field(default="chrome,code,spotify,discord,notepad,terminal", validation_alias="ALLOWED_APPS")
    sandbox_root: Path = Field(default=Path("./workspace"), validation_alias="SANDBOX_ROOT")
    resume_directories: str = Field(default="./resumes,~/Documents/Resumes,~/Documents/resumes", validation_alias="RESUME_DIRECTORIES")
    email_provider: str = Field(default="disabled", validation_alias="EMAIL_PROVIDER")
    calendar_provider: str = Field(default="disabled", validation_alias="CALENDAR_PROVIDER")
    export_dir: Path = Field(default=Path("./exports"), validation_alias="EXPORT_DIR")
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def allowed_app_set(self) -> set[str]:
        return {item.strip().lower() for item in self.allowed_apps.split(",") if item.strip()}

    @property
    def resume_paths(self) -> list[Path]:
        return [Path(item.strip()).expanduser() for item in self.resume_directories.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
