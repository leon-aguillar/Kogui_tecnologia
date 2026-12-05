"""Classe-mae das tabelas e utilidades comuns aos models."""
from datetime import datetime, timezone

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Nomes previsiveis para constraints e indices. Isso deixa as migrations
# deterministicas e permite alterar constraints depois (inclusive no SQLite).
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Classe-mae de todos os models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def agora_utc() -> datetime:
    """Data e hora atuais em UTC (usada nas colunas CriadoEm e AtualizadoEm)."""
    return datetime.now(timezone.utc)
