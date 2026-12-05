"""Converte excecoes em respostas JSON padronizadas: {"detail": "mensagem"}.

Erros de validacao do Pydantic (RequestValidationError) ficam com o formato
padrao do FastAPI (422 com `detail` em lista), que o front ja sabe ler.
"""
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors.excecoes import (
    DadosInvalidos,
    ErroDeNegocio,
    NaoAutenticado,
    NaoEncontrado,
    RegraViolada,
    SemPermissao,
)

logger = logging.getLogger(__name__)

# Status HTTP de cada excecao de dominio.
STATUS_POR_EXCECAO: dict[type[ErroDeNegocio], int] = {
    RegraViolada: 400,
    NaoAutenticado: 401,
    SemPermissao: 403,
    NaoEncontrado: 404,
    DadosInvalidos: 422,
}

# Mensagens em portugues para erros gerados pelo proprio framework (rota inexistente etc.).
MENSAGENS_HTTP = {
    401: "Não autenticado. Faça login para continuar.",
    403: "Você não tem permissão para realizar esta ação.",
    404: "Recurso não encontrado.",
    405: "Método não permitido para este recurso.",
}


def _resposta(status: int, mensagem: str, headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": mensagem}, headers=headers)


def registrar_tratadores(app: FastAPI) -> None:
    """Registra todos os tratadores de erro na aplicacao."""

    def _tratar_negocio(status: int):
        async def tratador(_request: Request, erro: ErroDeNegocio) -> JSONResponse:
            # 401 deve informar o esquema de autenticacao esperado.
            headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
            return _resposta(status, erro.mensagem, headers)

        return tratador

    for classe, status in STATUS_POR_EXCECAO.items():
        app.add_exception_handler(classe, _tratar_negocio(status))

    @app.exception_handler(StarletteHTTPException)
    async def tratar_http(_request: Request, erro: StarletteHTTPException) -> JSONResponse:
        mensagem = MENSAGENS_HTTP.get(erro.status_code) or str(erro.detail)
        return _resposta(erro.status_code, mensagem, getattr(erro, "headers", None))

    @app.exception_handler(Exception)
    async def tratar_inesperado(_request: Request, erro: Exception) -> JSONResponse:
        logger.exception("Erro inesperado", exc_info=erro)
        return _resposta(500, "Erro interno do servidor.")
