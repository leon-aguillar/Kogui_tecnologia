"""Tabela Favorito (associacao leitor x livro, com PK composta)."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, agora_utc

if TYPE_CHECKING:
    from app.models.livro import Livro
    from app.models.usuario import Usuario


class Favorito(Base):
    __tablename__ = "Favorito"

    # A PK composta (IDUsuario, IDLivro) impede favoritos duplicados.
    IDUsuario: Mapped[int] = mapped_column(
        ForeignKey("Usuario.IDUsuario", ondelete="CASCADE"), primary_key=True
    )
    IDLivro: Mapped[int] = mapped_column(
        ForeignKey("Livro.IDLivro", ondelete="CASCADE"), primary_key=True, index=True
    )
    CriadoEm: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora_utc, server_default=func.now()
    )

    usuario: Mapped[Usuario] = relationship(back_populates="favoritos")
    livro: Mapped[Livro] = relationship(back_populates="favoritos")
