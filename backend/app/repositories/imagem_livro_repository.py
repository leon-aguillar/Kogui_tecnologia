"""Operacoes sobre a tabela ImagemLivro. Sem regra de negocio.

As imagens sao compostas pelo Livro (cascade all, delete-orphan): adicionar e
remover acontece pela colecao do livro e e gravado no commit do LivroRepository.
"""
from sqlalchemy.orm import Session

from app.models.imagem_livro import ImagemLivro
from app.models.livro import Livro


class ImagemLivroRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def adicionar(self, livro: Livro, *, caminho: str, ordem: int) -> ImagemLivro:
        imagem = ImagemLivro(Caminho=caminho, Ordem=ordem)
        livro.imagens.append(imagem)
        return imagem

    def remover(self, livro: Livro, imagem: ImagemLivro) -> None:
        livro.imagens.remove(imagem)
