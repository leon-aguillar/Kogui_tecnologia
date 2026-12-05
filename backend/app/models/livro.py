"""Tabela Livro."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, agora_utc

if TYPE_CHECKING:
    from app.models.favorito import Favorito
    from app.models.imagem_livro import ImagemLivro
    from app.models.usuario import Usuario


class Livro(Base):
    __tablename__ = "Livro"

    IDLivro: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    Nome: Mapped[str] = mapped_column(String(255))
    Descricao: Mapped[str] = mapped_column(Text)
    Disponivel: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    # O autor e o escritor que publicou o livro.
    IDUsuario: Mapped[int] = mapped_column(
        ForeignKey("Usuario.IDUsuario", ondelete="RESTRICT"), index=True
    )
    CriadoEm: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora_utc, server_default=func.now()
    )
    AtualizadoEm: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=agora_utc,
        onupdate=agora_utc,
        server_default=func.now(),
    )

    autor: Mapped[Usuario] = relationship(back_populates="livros")
    # Composicao: as imagens pertencem ao livro e saem junto com ele.
    imagens: Mapped[list[ImagemLivro]] = relationship(
        back_populates="livro",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="ImagemLivro.Ordem",
    )
    favoritos: Mapped[list[Favorito]] = relationship(
        back_populates="livro", cascade="all, delete-orphan", passive_deletes=True
    )
