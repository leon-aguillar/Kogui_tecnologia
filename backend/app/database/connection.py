"""Engine e fabrica de sessoes do SQLAlchemy."""
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.config.settings import get_settings

settings = get_settings()

_eh_sqlite = settings.DATABASE_URL.startswith("sqlite")

# check_same_thread=False: o FastAPI atende requisicoes em threads diferentes.
engine: Engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if _eh_sqlite else {},
    pool_pre_ping=True,
)

if _eh_sqlite:

    @event.listens_for(engine, "connect")
    def _ativar_foreign_keys(dbapi_connection, _connection_record) -> None:
        """O SQLite ignora foreign keys por padrao; ativamos em cada conexao."""
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)
