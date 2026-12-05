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
