"""Consultas ao banco da tabela Usuario. Sem regra de negocio."""
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario


class UsuarioRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def buscar_por_id(self, id_usuario: int) -> Usuario | None:
        return self.db.get(Usuario, id_usuario)

    def buscar_por_login(self, login: str) -> Usuario | None:
        consulta = select(Usuario).where(func.lower(Usuario.Login) == login.lower())
        return self.db.scalars(consulta).first()

    def buscar_por_email(self, email: str) -> Usuario | None:
        consulta = select(Usuario).where(func.lower(Usuario.Email) == email.lower())
        return self.db.scalars(consulta).first()

    def listar_por_perfil(self, perfil: PerfilUsuario, *, limit: int, offset: int) -> list[Usuario]:
        """Usuarios de um perfil, do mais recente para o mais antigo."""
        consulta = (
            select(Usuario)
            .where(Usuario.Perfil == perfil)
            .order_by(Usuario.CriadoEm.desc(), Usuario.IDUsuario.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(consulta).all())

    def contar_por_perfil(self, perfil: PerfilUsuario) -> int:
        consulta = select(func.count()).select_from(Usuario).where(Usuario.Perfil == perfil)
        return self.db.scalar(consulta) or 0

    def criar(
        self,
        *,
        nome: str,
        email: str,
        login: str,
        senha_hash: str,
        perfil: PerfilUsuario,
    ) -> Usuario:
        """Grava o usuario. Se a unicidade for violada, desfaz e repassa IntegrityError."""
        usuario = Usuario(Nome=nome, Email=email, Login=login, SenhaHash=senha_hash, Perfil=perfil)
        self.db.add(usuario)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise
        self.db.refresh(usuario)
        return usuario
