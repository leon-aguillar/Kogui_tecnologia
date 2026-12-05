"""Dependencia que le o token se existir, sem obrigar (rotas publicas com token opcional).

Token ausente, invalido, expirado ou de usuario inativo resulta em None
(o requisitante e tratado como Visitante), nunca em erro.
"""
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.access_token.jwt_token import ler_token
from app.database.get_db import get_db
from app.dependencies.usuario_logado import esquema_bearer
from app.errors.excecoes import NaoAutenticado
from app.models.usuario import Usuario


def usuario_opcional(
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(esquema_bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> Usuario | None:
    if credenciais is None:
        return None
    try:
        dados = ler_token(credenciais.credentials)
    except NaoAutenticado:
        return None

    usuario = db.get(Usuario, dados.id_usuario)
    if usuario is None or not usuario.Ativo:
        return None
    return usuario


UsuarioOpcional = Annotated[Usuario | None, Depends(usuario_opcional)]
