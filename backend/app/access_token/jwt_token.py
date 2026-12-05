"""Criacao e leitura de tokens JWT (funcoes puras, sem acesso ao banco).

Usa PyJWT; se ela nao estiver instalada, usa python-jose.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.config.settings import get_settings
from app.errors.excecoes import NaoAutenticado

try:
    import jwt as _jwt

    if not hasattr(_jwt, "InvalidTokenError"):  # outro pacote chamado "jwt"
        raise ImportError
    _ERROS_JWT: tuple[type[Exception], ...] = (_jwt.InvalidTokenError,)
except ImportError:  # pragma: no cover - depende do requirements.txt
    from jose import JWTError, jwt as _jwt

    _ERROS_JWT = (JWTError,)

ALGORITMO = "HS256"


@dataclass(frozen=True)
class DadosDoToken:
    """Informacoes lidas de um token valido."""

    id_usuario: int
    perfil: str


def criar_token(id_usuario: int, perfil: str, expira_em_minutos: int | None = None) -> str:
    """Gera um JWT assinado com `sub` (IDUsuario), `perfil`, `iat` e `exp`."""
    settings = get_settings()
    minutos = expira_em_minutos if expira_em_minutos is not None else settings.JWT_EXPIRE_MINUTES
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(id_usuario),  # o padrao JWT exige texto em "sub"
        "perfil": perfil,
        "iat": int(agora.timestamp()),
        "exp": int((agora + timedelta(minutes=minutos)).timestamp()),
    }
    token = _jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITMO)
    return token.decode("utf-8") if isinstance(token, bytes) else token


def ler_token(token: str) -> DadosDoToken:
    """Valida assinatura e validade. Qualquer problema lanca NaoAutenticado (401)."""
    try:
        payload = _jwt.decode(token, get_settings().JWT_SECRET, algorithms=[ALGORITMO])
        return DadosDoToken(id_usuario=int(payload["sub"]), perfil=str(payload["perfil"]))
    except (*_ERROS_JWT, KeyError, TypeError, ValueError) as erro:
        raise NaoAutenticado("Token inválido ou expirado.") from erro
