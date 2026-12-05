"""Consultas ao banco da tabela Livro. Sem regra de negocio."""
from dataclasses import dataclass

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.livro import Livro
from app.models.usuario import Usuario


@dataclass(frozen=True)
class FiltroLivros:
    """Filtros combinaveis (todos opcionais). Textos comparam sem diferenciar maiusculas."""

    id_autor: int | None = None  # livros de um escritor especifico
    nome: str | None = None  # titulo contem o texto
    autor: str | None = None  # nome do escritor contem o texto
    busca: str | None = None  # titulo OU nome do escritor contem o texto
    disponivel: bool | None = None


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

    def listar_publicos(
        self,
        *,
        nome: str | None,
        autor: str | None,
        busca: str | None,
        limit: int,
        offset: int,
    ) -> list[Livro]:
        """Catalogo publico: somente livros disponiveis."""
        filtro = FiltroLivros(nome=nome, autor=autor, busca=busca, disponivel=True)
        return self._listar(filtro, limit=limit, offset=offset)

    def contar_publicos(self, *, nome: str | None, autor: str | None, busca: str | None) -> int:
        return self._contar(FiltroLivros(nome=nome, autor=autor, busca=busca, disponivel=True))

    def listar_do_autor(self, id_usuario: int, *, limit: int, offset: int) -> list[Livro]:
        return self._listar(FiltroLivros(id_autor=id_usuario), limit=limit, offset=offset)

    def contar_do_autor(self, id_usuario: int) -> int:
        return self._contar(FiltroLivros(id_autor=id_usuario))

    def listar_todos(
        self, *, autor: str | None, disponivel: bool | None, limit: int, offset: int
    ) -> list[Livro]:
        filtro = FiltroLivros(autor=autor, disponivel=disponivel)
        return self._listar(filtro, limit=limit, offset=offset)

    def contar_todos(self, *, autor: str | None, disponivel: bool | None) -> int:
        return self._contar(FiltroLivros(autor=autor, disponivel=disponivel))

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

    @staticmethod
    def _filtrar(consulta: Select, filtro: FiltroLivros) -> Select:
        if filtro.id_autor is not None:
            consulta = consulta.where(Livro.IDUsuario == filtro.id_autor)
        if filtro.disponivel is not None:
            consulta = consulta.where(Livro.Disponivel == filtro.disponivel)
        if filtro.nome:
            consulta = consulta.where(
                func.lower(Livro.Nome).contains(filtro.nome.lower(), autoescape=True)
            )
        if filtro.autor or filtro.busca:
            # O nome do escritor fica em Usuario: junta uma unica vez.
            consulta = consulta.join(Usuario, Usuario.IDUsuario == Livro.IDUsuario)
            if filtro.autor:
                consulta = consulta.where(
                    func.lower(Usuario.Nome).contains(filtro.autor.lower(), autoescape=True)
                )
            if filtro.busca:
                texto = filtro.busca.lower()
                consulta = consulta.where(
                    or_(
                        func.lower(Livro.Nome).contains(texto, autoescape=True),
                        func.lower(Usuario.Nome).contains(texto, autoescape=True),
                    )
                )
        return consulta

    def _listar(self, filtro: FiltroLivros, *, limit: int, offset: int) -> list[Livro]:
        consulta = self._filtrar(select(Livro), filtro)
        consulta = (
            consulta.options(joinedload(Livro.autor), selectinload(Livro.imagens))
            .order_by(Livro.CriadoEm.desc(), Livro.IDLivro.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(consulta).unique().all())

    def _contar(self, filtro: FiltroLivros) -> int:
        consulta = self._filtrar(select(func.count(Livro.IDLivro)).select_from(Livro), filtro)
        return self.db.scalar(consulta) or 0
