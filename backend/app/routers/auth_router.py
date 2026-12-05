"""Rotas de autenticacao. Apenas HTTP: delega ao service e devolve schemas."""
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.get_db import get_db
from app.schemas.auth_schemas import CadastroLeitorRequest, LoginRequest, LoginResponse
from app.schemas.usuario_schemas import UsuarioResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def obter_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(db)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Entrar na plataforma",
    responses={401: {"description": "Login ou senha inválidos"}, 403: {"description": "Usuário inativo"}},
)
def login(
    dados: LoginRequest,
    service: Annotated[AuthService, Depends(obter_auth_service)],
) -> LoginResponse:
    resultado = service.login(dados)
    return LoginResponse(
        access_token=resultado.token,
        token_type="bearer",
        usuario=UsuarioResponse.model_validate(resultado.usuario),
    )


@router.post(
    "/cadastro",
    response_model=UsuarioResponse,
    status_code=201,
    summary="Autocadastro de leitor",
    responses={400: {"description": "Login ou e-mail já cadastrado"}},
)
def cadastrar_leitor(
    dados: CadastroLeitorRequest,
    service: Annotated[AuthService, Depends(obter_auth_service)],
) -> UsuarioResponse:
    usuario = service.cadastrar_leitor(dados)
    return UsuarioResponse.model_validate(usuario)
