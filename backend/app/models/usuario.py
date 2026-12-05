"""Tabela Usuario."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, String, func, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, agora_utc
from app.models.perfil_usuario import PerfilUsuario

if TYPE_CHECKING:
    from app.models.favorito import Favorito
    from app.models.livro import Livro


class Usuario(Base):
    __tablename__ = "Usuario"
    __table_args__ = (
        CheckConstraint(
            '"Perfil" IN (\'LEITOR\', \'ESCRITOR\', \'BACKOFFICE\')',
            name="perfil_valido",
        ),
    )

    IDUsuario: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    Nome: Mapped[str] = mapped_column(String(150))
    Email: Mapped[str] = mapped_column(String(255), unique=True)
    Login: Mapped[str] = mapped_column(String(50), unique=True)
    SenhaHash: Mapped[str] = mapped_column(String(255))
    Perfil: Mapped[PerfilUsuario] = mapped_column(
        Enum(
            PerfilUsuario,
            name="PerfilUsuario",
            native_enum=False,
            length=20,
            values_callable=lambda e: [m.value for m in e],
        )
    )
    Ativo: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    CriadoEm: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora_utc, server_default=func.now()
    )

    # Livros publicados (so faz sentido para o perfil ESCRITOR).
    livros: Mapped[list[Livro]] = relationship(back_populates="autor")
    favoritos: Mapped[list[Favorito]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", passive_deletes=True
    )
