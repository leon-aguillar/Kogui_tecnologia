"""Rotas de favoritos (somente LEITOR). Apenas HTTP: delega ao service."""
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database.get_db import get_db
from app.dependencies.exigir_perfil import exigir_perfil
from app.models.usuario import Usuario
from app.schemas.livro_schemas import LivroResponse
from app.services.favorito_service import FavoritoService

router = APIRouter(
    prefix="/favoritos",
    tags=["Favoritos"],
    responses={
        401: {"description": "Não autenticado"},
        403: {"description": "Apenas leitores têm favoritos"},
    },
)

Leitor = Annotated[Usuario, Depends(exigir_perfil("LEITOR"))]


def obter_favorito_service(db: Annotated[Session, Depends(get_db)]) -> FavoritoService:
    return FavoritoService(db)


ServicoFavorito = Annotated[FavoritoService, Depends(obter_favorito_service)]


@router.get("", response_model=list[LivroResponse], summary="Listar meus favoritos")
def listar_favoritos(leitor: Leitor, service: ServicoFavorito) -> list[LivroResponse]:
    return [LivroResponse.de_livro(livro) for livro in service.listar(leitor)]


@router.put(
    "/{id_livro}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Favoritar livro (idempotente)",
    responses={404: {"description": "Livro inexistente ou indisponível"}},
)
def favoritar(id_livro: int, leitor: Leitor, service: ServicoFavorito) -> Response:
    service.favoritar(leitor, id_livro)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/{id_livro}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Remover dos favoritos (idempotente)",
)
def desfavoritar(id_livro: int, leitor: Leitor, service: ServicoFavorito) -> Response:
    service.desfavoritar(leitor, id_livro)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
