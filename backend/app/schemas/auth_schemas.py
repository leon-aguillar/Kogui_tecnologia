"""Schemas de autenticacao e autocadastro."""
from typing import Annotated

from pydantic import BaseModel, StringConstraints

from app.schemas.usuario_schemas import LoginTexto, NovoUsuarioBase, UsuarioResponse


class LoginRequest(BaseModel):
    Login: LoginTexto
    # Sem regra de tamanho minimo: senha errada deve dar 401, nao 422.
    Senha: Annotated[str, StringConstraints(min_length=1, max_length=128)]


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioResponse


class CadastroLeitorRequest(NovoUsuarioBase):
    """Corpo de POST /auth/cadastro. O perfil e sempre LEITOR (definido no service)."""
