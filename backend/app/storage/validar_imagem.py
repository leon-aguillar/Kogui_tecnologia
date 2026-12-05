"""Validacao de imagens enviadas: PNG, JPG ou WebP, com no maximo 5 MB.

O tipo e conferido pelos bytes iniciais do arquivo (assinatura), nao pelo
nome nem pelo Content-Type informados pelo cliente.
"""
from dataclasses import dataclass

from app.errors.excecoes import DadosInvalidos

TAMANHO_MAXIMO_BYTES = 5 * 1024 * 1024  # 5 MB por arquivo


@dataclass(frozen=True)
class ArquivoEnviado:
    """Arquivo ja lido da requisicao (os services nao conhecem UploadFile/HTTP)."""

    nome: str
    conteudo: bytes


def detectar_extensao(conteudo: bytes) -> str | None:
    """Devolve 'png', 'jpg' ou 'webp' conforme a assinatura do arquivo; None se nao for suportado."""
    if conteudo.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if conteudo.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if conteudo[:4] == b"RIFF" and conteudo[8:12] == b"WEBP":
        return "webp"
    return None


def validar_imagem(arquivo: ArquivoEnviado) -> str:
    """Valida o arquivo e devolve a extensao a usar. Problema -> DadosInvalidos (422)."""
    if not arquivo.conteudo:
        raise DadosInvalidos(f'O arquivo "{arquivo.nome}" está vazio.')
    if len(arquivo.conteudo) > TAMANHO_MAXIMO_BYTES:
        raise DadosInvalidos(f'O arquivo "{arquivo.nome}" excede o tamanho máximo de 5 MB.')
    extensao = detectar_extensao(arquivo.conteudo)
    if extensao is None:
        raise DadosInvalidos(f'O arquivo "{arquivo.nome}" não é uma imagem PNG, JPG ou WebP válida.')
    return extensao
