"""Tabela ImagemLivro (composicao: pertence a um Livro)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.livro import Livro


class ImagemLivro(Base):
    __tablename__ = "ImagemLivro"

    IDImagemLivro: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    IDLivro: Mapped[int] = mapped_column(
        ForeignKey("Livro.IDLivro", ondelete="CASCADE"), index=True
    )
    Caminho: Mapped[str] = mapped_column(String(500))
    Ordem: Mapped[int]

    livro: Mapped[Livro] = relationship(back_populates="imagens")
