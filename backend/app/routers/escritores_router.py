"""Rotas de escritores. Acesso exclusivo do BACKOFFICE. Apenas HTTP: delega ao service."""
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.get_db import get_db
from app.dependencies.exigir_perfil import exigir_perfil
from app.dependencies.paginacao import PaginacaoDep
from app.schemas.paginacao_schemas import Page
from app.schemas.usuario_schemas import EscritorCreateRequest, UsuarioResponse
from app.services.escritor_service import EscritorService

router = APIRouter(
    prefix="/escritores",
    tags=["Escritores"],
    # Sem token -> 401; perfil diferente de BACKOFFICE -> 403.
    dependencies=[Depends(exigir_perfil("BACKOFFICE"))],
    responses={
        401: {"description": "Não autenticado"},
        403: {"description": "Apenas o BackOffice pode acessar"},
    },
)


def obter_escritor_service(db: Annotated[Session, Depends(get_db)]) -> EscritorService:
    return EscritorService(db)


@router.get("", response_model=Page[UsuarioResponse], summary="Listar escritores")
def listar_escritores(
    paginacao: PaginacaoDep,
    service: Annotated[EscritorService, Depends(obter_escritor_service)],
) -> Page[UsuarioResponse]:
    escritores, total = service.listar(page=paginacao.page, page_size=paginacao.page_size)
    return Page[UsuarioResponse](
        items=[UsuarioResponse.model_validate(e) for e in escritores],
        total=total,
        page=paginacao.page,
        page_size=paginacao.page_size,
    )


@router.post(
    "",
    response_model=UsuarioResponse,
    status_code=201,
    summary="Cadastrar escritor",
    responses={400: {"description": "Login ou e-mail já cadastrado"}},
)
def cadastrar_escritor(
    dados: EscritorCreateRequest,
    service: Annotated[EscritorService, Depends(obter_escritor_service)],
) -> UsuarioResponse:
    return UsuarioResponse.model_validate(service.cadastrar(dados))
