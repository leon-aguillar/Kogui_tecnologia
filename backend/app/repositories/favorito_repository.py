"""Consultas ao banco da tabela Favorito. Sem regra de negocio."""
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.favorito import Favorito
from app.models.livro import Livro


class FavoritoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def existe(self, id_usuario: int, id_livro: int) -> bool:
        return self.db.get(Favorito, (id_usuario, id_livro)) is not None

    def adicionar(self, id_usuario: int, id_livro: int) -> None:
        """Grava o favorito. Se outra requisicao gravou o mesmo par ao mesmo tempo
        (PK composta), considera que ja existe, sem erro."""
        self.db.add(Favorito(IDUsuario=id_usuario, IDLivro=id_livro))
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()

    def remover(self, id_usuario: int, id_livro: int) -> None:
        """Apaga o favorito, se existir."""
        self.db.execute(
            delete(Favorito).where(
                Favorito.IDUsuario == id_usuario, Favorito.IDLivro == id_livro
            )
        )
        self.db.commit()

    def listar_livros_disponiveis(self, id_usuario: int) -> list[Livro]:
        """Livros favoritados e ainda disponiveis, do favoritado mais recente para o mais antigo."""
        consulta = (
            select(Livro)
            .join(Favorito, Favorito.IDLivro == Livro.IDLivro)
            .where(Favorito.IDUsuario == id_usuario, Livro.Disponivel.is_(True))
            .options(joinedload(Livro.autor), selectinload(Livro.imagens))
            .order_by(Favorito.CriadoEm.desc(), Livro.IDLivro.desc())
        )
        return list(self.db.scalars(consulta).unique().all())
