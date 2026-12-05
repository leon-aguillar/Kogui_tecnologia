"""Consultas ao banco da tabela Livro (metodos de gestao). Sem regra de negocio."""
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.livro import Livro
from app.models.usuario import Usuario


class LivroRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # ----- leitura -----

    def buscar_por_id(self, id_livro: int) -> Livro | None:
        consulta = (
            select(Livro)
            .where(Livro.IDLivro == id_livro)
            .options(joinedload(Livro.autor), selectinload(Livro.imagens))
        )
        return self.db.scalars(consulta).first()

    def listar_do_autor(self, id_usuario: int, *, limit: int, offset: int) -> list[Livro]:
        return self._listar(id_autor=id_usuario, limit=limit, offset=offset)

    def contar_do_autor(self, id_usuario: int) -> int:
        return self._contar(id_autor=id_usuario)

    def listar_todos(
        self, *, autor: str | None, disponivel: bool | None, limit: int, offset: int
    ) -> list[Livro]:
        return self._listar(autor=autor, disponivel=disponivel, limit=limit, offset=offset)

    def contar_todos(self, *, autor: str | None, disponivel: bool | None) -> int:
        return self._contar(autor=autor, disponivel=disponivel)

    # ----- escrita -----

    def adicionar(self, livro: Livro) -> None:
        """Marca o livro (e suas imagens, em cascata) para gravacao no proximo commit."""
        self.db.add(livro)

    def confirmar(self) -> None:
        self.db.commit()

    def desfazer(self) -> None:
        self.db.rollback()

    def atualizar(self, livro: Livro) -> None:
        """Recarrega o livro do banco depois do commit."""
        self.db.refresh(livro)

    # ----- internos -----

    def _filtrar(
        self,
        consulta: Select,
        *,
        id_autor: int | None,
        autor: str | None,
        disponivel: bool | None,
    ) -> Select:
        if id_autor is not None:
            consulta = consulta.where(Livro.IDUsuario == id_autor)
        if autor:
            consulta = consulta.join(Usuario, Usuario.IDUsuario == Livro.IDUsuario).where(
                func.lower(Usuario.Nome).contains(autor.lower(), autoescape=True)
            )
        if disponivel is not None:
            consulta = consulta.where(Livro.Disponivel == disponivel)
        return consulta

    def _listar(
        self,
        *,
        limit: int,
        offset: int,
        id_autor: int | None = None,
        autor: str | None = None,
        disponivel: bool | None = None,
    ) -> list[Livro]:
        consulta = self._filtrar(
            select(Livro), id_autor=id_autor, autor=autor, disponivel=disponivel
        )
        consulta = (
            consulta.options(joinedload(Livro.autor), selectinload(Livro.imagens))
            .order_by(Livro.CriadoEm.desc(), Livro.IDLivro.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(consulta).unique().all())

    def _contar(
        self,
        *,
        id_autor: int | None = None,
        autor: str | None = None,
        disponivel: bool | None = None,
    ) -> int:
        consulta = self._filtrar(
            select(func.count(Livro.IDLivro)).select_from(Livro),
            id_autor=id_autor,
            autor=autor,
            disponivel=disponivel,
        )
        return self.db.scalar(consulta) or 0
