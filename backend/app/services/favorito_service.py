"""Regras de negocio de favoritos. Nao conhece HTTP."""
from sqlalchemy.orm import Session

from app.errors.excecoes import NaoEncontrado
from app.models.livro import Livro
from app.models.usuario import Usuario
from app.repositories.favorito_repository import FavoritoRepository
from app.repositories.livro_repository import LivroRepository
from app.services.livro_permissao import pode_ver


class FavoritoService:
    def __init__(self, db: Session) -> None:
        self.favoritos = FavoritoRepository(db)
        self.livros = LivroRepository(db)

    def listar(self, leitor: Usuario) -> list[Livro]:
        """Favoritos do leitor. Livros que ficaram indisponiveis nao aparecem."""
        return self.favoritos.listar_livros_disponiveis(leitor.IDUsuario)

    def favoritar(self, leitor: Usuario, id_livro: int) -> None:
        """Idempotente: favoritar de novo nao gera erro. Livro inexistente ou
        indisponivel para o leitor responde 404."""
        livro = self.livros.buscar_por_id(id_livro)
        if livro is None or not pode_ver(leitor, livro):
            raise NaoEncontrado("Livro não encontrado.")
        if not self.favoritos.existe(leitor.IDUsuario, id_livro):
            self.favoritos.adicionar(leitor.IDUsuario, id_livro)

    def desfavoritar(self, leitor: Usuario, id_livro: int) -> None:
        """Idempotente e sem checar disponibilidade: o leitor sempre consegue limpar
        a propria lista, inclusive de livros que depois ficaram ocultos."""
        self.favoritos.remover(leitor.IDUsuario, id_livro)
