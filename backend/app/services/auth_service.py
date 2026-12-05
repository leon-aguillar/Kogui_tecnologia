"""Regras de negocio de login e autocadastro de leitor. Nao conhece HTTP."""
from dataclasses import dataclass
from functools import cache

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.access_token.jwt_token import criar_token
from app.errors.excecoes import NaoAutenticado, RegraViolada, SemPermissao
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.schemas.auth_schemas import CadastroLeitorRequest, LoginRequest
from app.security.password_hash import gerar_hash, verificar_senha

MENSAGEM_CREDENCIAIS = "Login ou senha inválidos."
MENSAGEM_DUPLICADO = "Login ou e-mail já cadastrado."


@cache
def _hash_falso() -> str:
    """Hash usado quando o login nao existe, para que o tempo de resposta seja
    parecido com o de um login existente (evita descobrir logins por tempo)."""
    return gerar_hash("senha-inexistente")


@dataclass(frozen=True)
class ResultadoLogin:
    token: str
    usuario: Usuario


class AuthService:
    def __init__(self, db: Session) -> None:
        self.usuarios = UsuarioRepository(db)

    def login(self, dados: LoginRequest) -> ResultadoLogin:
        usuario = self.usuarios.buscar_por_login(dados.Login)

        if usuario is None:
            verificar_senha(dados.Senha, _hash_falso())
            raise NaoAutenticado(MENSAGEM_CREDENCIAIS)
        if not verificar_senha(dados.Senha, usuario.SenhaHash):
            raise NaoAutenticado(MENSAGEM_CREDENCIAIS)
        # So revelamos que a conta esta inativa depois de a senha estar correta.
        if not usuario.Ativo:
            raise SemPermissao("Usuário inativo.")

        token = criar_token(usuario.IDUsuario, usuario.Perfil.value)
        return ResultadoLogin(token=token, usuario=usuario)

    def cadastrar_leitor(self, dados: CadastroLeitorRequest) -> Usuario:
        """Autocadastro: o perfil e sempre LEITOR, qualquer que seja o corpo enviado."""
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
                perfil=PerfilUsuario.LEITOR,
            )
        except IntegrityError as erro:  # corrida entre duas requisicoes iguais
            raise RegraViolada(MENSAGEM_DUPLICADO) from erro
