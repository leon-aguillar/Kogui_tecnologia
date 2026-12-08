"""Rotas de gestao de livros (escritor e BackOffice). Apenas HTTP: delega ao service."""
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from app.database.get_db import get_db
from app.dependencies.exigir_perfil import exigir_perfil
from app.dependencies.paginacao import PaginacaoDep
from app.models.usuario import Usuario
from app.schemas.livro_schemas import LivroResponse, VisibilidadeRequest
from app.schemas.paginacao_schemas import Page
from app.services.livro_service import DadosLivro, LivroService
from app.storage.validar_imagem import TAMANHO_MAXIMO_BYTES, ArquivoEnviado

router = APIRouter(
    tags=["Livros — gestão"],
    responses={401: {"description": "Não autenticado"}, 403: {"description": "Sem permissão"}},
)

Escritor = Annotated[Usuario, Depends(exigir_perfil("ESCRITOR"))]
EscritorOuBackoffice = Annotated[Usuario, Depends(exigir_perfil("ESCRITOR", "BACKOFFICE"))]
Backoffice = Annotated[Usuario, Depends(exigir_perfil("BACKOFFICE"))]


def obter_livro_service(db: Annotated[Session, Depends(get_db)]) -> LivroService:
    return LivroService(db)


ServicoLivro = Annotated[LivroService, Depends(obter_livro_service)]


def _ler_arquivos(imagens: list[UploadFile] | None) -> list[ArquivoEnviado]:
    """Converte os UploadFile em bytes. Le no maximo 5 MB + 1 byte por arquivo: o
    excesso e detectado na validacao sem carregar arquivos enormes na memoria."""
    arquivos: list[ArquivoEnviado] = []
    for arquivo in imagens or []:
        if not arquivo.filename:  # campo de arquivo enviado vazio pelo navegador
            continue
        arquivos.append(
            ArquivoEnviado(nome=arquivo.filename, conteudo=arquivo.file.read(TAMANHO_MAXIMO_BYTES + 1))
        )
    return arquivos


def _pagina(livros, total: int, page: int, page_size: int) -> Page[LivroResponse]:
    return Page[LivroResponse](
        items=[LivroResponse.de_livro(l) for l in livros],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/livros",
    response_model=LivroResponse,
    status_code=201,
    summary="Publicar livro (multipart/form-data)",
    responses={
        400: {"description": "Campo Ordem mal formado"},
        422: {"description": "Dados inválidos, arquivo inválido ou menos de 3 imagens"},
    },
)
def criar_livro(
    escritor: Escritor,
    service: ServicoLivro,
    Nome: Annotated[str, Form(min_length=1, max_length=255, pattern=r"\S")],
    Descricao: Annotated[str, Form(min_length=1, pattern=r"\S")],
    Disponivel: Annotated[bool, Form()] = True,
    Ordem: Annotated[str | None, Form(description='JSON, ex.: ["nova:0","nova:1","nova:2"]')] = None,
    Imagens: Annotated[list[UploadFile] | None, File(description="Imagens novas, na ordem enviada")] = None,
) -> LivroResponse:
    livro = service.criar(
        escritor,
        DadosLivro(nome=Nome, descricao=Descricao, disponivel=Disponivel, ordem=Ordem, arquivos=_ler_arquivos(Imagens)),
    )
    return LivroResponse.de_livro(livro)


@router.put(
    "/livros/{id_livro}",
    response_model=LivroResponse,
    summary="Editar livro (multipart/form-data)",
    responses={
        400: {"description": "Campo Ordem mal formado"},
        404: {"description": "Livro não encontrado"},
        422: {"description": "Dados inválidos, arquivo inválido ou menos de 3 imagens"},
    },
)
def editar_livro(
    id_livro: int,
    usuario: EscritorOuBackoffice,
    service: ServicoLivro,
    Nome: Annotated[str, Form(min_length=1, max_length=255, pattern=r"\S")],
    Descricao: Annotated[str, Form(min_length=1, pattern=r"\S")],
    Disponivel: Annotated[bool | None, Form(description="Se omitido, mantém o valor atual")] = None,
    Ordem: Annotated[
        str | None, Form(description='JSON, ex.: ["existente:12","nova:0","existente:15"]')
    ] = None,
    Imagens: Annotated[list[UploadFile] | None, File(description="Imagens novas, na ordem enviada")] = None,
) -> LivroResponse:
    livro = service.editar(
        usuario,
        id_livro,
        DadosLivro(nome=Nome, descricao=Descricao, disponivel=Disponivel, ordem=Ordem, arquivos=_ler_arquivos(Imagens)),
    )
    return LivroResponse.de_livro(livro)


@router.patch(
    "/livros/{id_livro}/visibilidade",
    response_model=LivroResponse,
    summary="Alterar visibilidade do livro",
    responses={404: {"description": "Livro não encontrado"}},
)
def alterar_visibilidade(
    id_livro: int,
    dados: VisibilidadeRequest,
    usuario: EscritorOuBackoffice,
    service: ServicoLivro,
) -> LivroResponse:
    return LivroResponse.de_livro(service.alterar_visibilidade(usuario, id_livro, dados.Disponivel))


@router.get("/meus-livros", response_model=Page[LivroResponse], summary="Listar os livros do escritor")
def listar_meus_livros(
    escritor: Escritor,
    paginacao: PaginacaoDep,
    service: ServicoLivro,
) -> Page[LivroResponse]:
    livros, total = service.listar_meus(escritor, page=paginacao.page, page_size=paginacao.page_size)
    return _pagina(livros, total, paginacao.page, paginacao.page_size)


@router.get("/publicacoes", response_model=Page[LivroResponse], summary="Listar todas as publicações")
def listar_publicacoes(
    _backoffice: Backoffice,
    paginacao: PaginacaoDep,
    service: ServicoLivro,
    autor: Annotated[str | None, Query(description="Nome do escritor contém o texto")] = None,
    disponivel: Annotated[bool | None, Query(description="true ou false")] = None,
) -> Page[LivroResponse]:
    livros, total = service.listar_publicacoes(
        page=paginacao.page, page_size=paginacao.page_size, autor=autor, disponivel=disponivel
    )
    return _pagina(livros, total, paginacao.page, paginacao.page_size)
