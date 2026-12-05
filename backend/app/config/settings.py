"""Configuracao da aplicacao, lida do arquivo .env (pydantic-settings)."""
from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

# Pasta backend/ (settings.py esta em backend/app/config/).
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Banco de dados (SQLite por padrao; PostgreSQL trocando so esta URL).
    DATABASE_URL: str = "sqlite:///./kogui.db"

    # JWT. O segredo e obrigatorio: sem ele a aplicacao nao inicia.
    JWT_SECRET: str
    JWT_EXPIRE_MINUTES: int = 60

    # Uploads e CORS.
    UPLOAD_DIR: str = "uploads"
    CORS_ORIGINS: str = "http://localhost:4200"

    # BackOffice inicial (usado apenas pelo seed).
    ADMIN_NOME: str | None = None
    ADMIN_EMAIL: str | None = None
    ADMIN_LOGIN: str | None = None
    ADMIN_SENHA: str | None = None

      
      
        # Escritor de demonstração (seed)
    ESCRITOR_NOME: str = "Escritor Demo"
    ESCRITOR_EMAIL: str = "escritor@kogui.com"
    ESCRITOR_LOGIN: str = "escritor"
    ESCRITOR_SENHA: str = "kogui123"




    # Leitor de demonstração (seed)
    LEITOR_NOME: str = "Leitor Demo"
    LEITOR_EMAIL: str = "leitor@kogui.com"
    LEITOR_LOGIN: str = "leitor"
    LEITOR_SENHA: str = "kogui123"




    @field_validator("DATABASE_URL")
    @classmethod
    def _sqlite_relativo_a_backend(cls, valor: str) -> str:
        """Faz 'sqlite:///./kogui.db' apontar sempre para backend/kogui.db,
        independentemente da pasta de onde o comando e executado."""
        url = make_url(valor)
        if url.get_backend_name() == "sqlite" and url.database and url.database != ":memory:":
            caminho = Path(url.database)
            if not caminho.is_absolute():
                url = url.set(database=str((BASE_DIR / caminho).resolve()))
                return url.render_as_string(hide_password=False)
        return valor

    @property
    def cors_origins_lista(self) -> list[str]:
        """CORS_ORIGINS (separado por virgula) como lista."""
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def upload_path(self) -> Path:
        """Pasta de uploads como caminho absoluto."""
        caminho = Path(self.UPLOAD_DIR)
        return caminho if caminho.is_absolute() else (BASE_DIR / caminho).resolve()


@lru_cache
def get_settings() -> Settings:
    """Instancia unica das configuracoes (cacheada)."""
    return Settings()
