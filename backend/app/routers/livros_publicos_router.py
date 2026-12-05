"""Rotas publicas de livros: catalogo e detalhe. Apenas HTTP: delega ao service."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.get_db import get_db
from app.dependencies.paginacao import PaginacaoDep
from app.dependencies.usuario_opcional import UsuarioOpcional
from app.schemas.livro_schemas import LivroResponse
from app.schemas.paginacao_schemas import Page
from app.services.livro_service import LivroService

router = APIRouter(tags=["Livros — catálogo público"])


def obter_livro_service(db: Annotated[Session, Depends(get_db)]) -> LivroService:
    return LivroService(db)


@router.get(
    "/livros",
    response_model=Page[LivroResponse],
    summary="Catálogo público (somente livros disponíveis)",
)
def listar_catalogo(
    paginacao: PaginacaoDep,
    service: Annotated[LivroService, Depends(obter_livro_service)],
    nome: Annotated[str | None, Query(max_length=255, description="Título contém o texto")] = None,
    autor: Annotated[str | None, Query(max_length=150, description="Nome do escritor contém o texto")] = None,
    busca: Annotated[
        str | None, Query(max_length=255, description="Título OU nome do escritor contém o texto")
    ] = None,
) -> Page[LivroResponse]:
    livros, total = service.listar_publicos(
        page=paginacao.page,
        page_size=paginacao.page_size,
        nome=nome,
        autor=autor,
        busca=busca,
    )
    return Page[LivroResponse](
        items=[LivroResponse.de_livro(livro) for livro in livros],
        total=total,
        page=paginacao.page,
        page_size=paginacao.page_size,
    )


@router.get(
    "/livros/{id_livro}",
    response_model=LivroResponse,
    summary="Detalhe do livro (token opcional)",
    responses={404: {"description": "Livro inexistente ou indisponível para quem pediu"}},
)
def obter_livro(
    id_livro: int,
    usuario: UsuarioOpcional,
    service: Annotated[LivroService, Depends(obter_livro_service)],
) -> LivroResponse:
    return LivroResponse.de_livro(service.obter(usuario, id_livro))
