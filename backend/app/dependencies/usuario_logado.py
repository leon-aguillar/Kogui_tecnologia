"""Dependencia que exige token valido e devolve o Usuario autenticado (401/403)."""
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.access_token.jwt_token import ler_token
from app.database.get_db import get_db
from app.errors.excecoes import NaoAutenticado, SemPermissao
from app.models.usuario import Usuario

# auto_error=False: quem decide o status e a nossa excecao (401), nao o FastAPI.
esquema_bearer = HTTPBearer(auto_error=False, description="Token JWT obtido em POST /auth/login")


def usuario_logado(
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(esquema_bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> Usuario:
    if credenciais is None:
        raise NaoAutenticado()

    dados = ler_token(credenciais.credentials)  # token invalido/expirado -> 401

    # Unico acesso direto ao banco fora dos repositories: a Parte 3 pode mover
    # esta busca para usuario_repository sem alterar a assinatura desta funcao.
    usuario = db.get(Usuario, dados.id_usuario)
    if usuario is None:
        raise NaoAutenticado("Token inválido ou expirado.")
    if not usuario.Ativo:
        raise SemPermissao("Usuário inativo.")
    return usuario


UsuarioLogado = Annotated[Usuario, Depends(usuario_logado)]
