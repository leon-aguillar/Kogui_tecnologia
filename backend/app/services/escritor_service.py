"""Regras de negocio do cadastro e da listagem de escritores. Nao conhece HTTP."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors.excecoes import RegraViolada
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.schemas.usuario_schemas import EscritorCreateRequest
from app.security.password_hash import gerar_hash


class EscritorService:
    def __init__(self, db: Session) -> None:
        self.usuarios = UsuarioRepository(db)

    def cadastrar(self, dados: EscritorCreateRequest) -> Usuario:
        """Cadastra um escritor. O perfil e sempre ESCRITOR, qualquer que seja o corpo enviado."""
        if self.usuarios.buscar_por_login(dados.Login) is not None:
            raise RegraViolada("Login já cadastrado.")
        if self.usuarios.buscar_por_email(dados.Email) is not None:
            raise RegraViolada("E-mail já cadastrado.")

        try:
            return self.usuarios.criar(
                nome=dados.Nome,
                email=dados.Email,
                login=dados.Login,
                senha_hash=gerar_hash(dados.Senha),
                perfil=PerfilUsuario.ESCRITOR,
            )
        except IntegrityError as erro:  # corrida entre duas requisicoes iguais
            raise RegraViolada("Login ou e-mail já cadastrado.") from erro

    def listar(self, *, page: int, page_size: int) -> tuple[list[Usuario], int]:
        """Escritores da pagina pedida e o total de escritores."""
        itens = self.usuarios.listar_por_perfil(
            PerfilUsuario.ESCRITOR, limit=page_size, offset=(page - 1) * page_size
        )
        total = self.usuarios.contar_por_perfil(PerfilUsuario.ESCRITOR)
        return itens, total
