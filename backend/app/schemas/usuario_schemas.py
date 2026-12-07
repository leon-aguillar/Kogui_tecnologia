"""Schemas de Usuario. SenhaHash NUNCA aparece em nenhuma resposta."""
from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints

from app.models.perfil_usuario import PerfilUsuario


def _tornar_utc(valor: datetime) -> datetime:
    """O SQLite devolve datas sem fuso; como sao gravadas em UTC, marcamos como UTC
    para que o JSON saia em ISO-8601 com fuso (ex.: 2026-12-04T10:00:00Z)."""
    return valor.replace(tzinfo=timezone.utc) if valor.tzinfo is None else valor


# Reutilizavel nos demais schemas de resposta (ex.: LivroResponse).
DataUtc = Annotated[datetime, AfterValidator(_tornar_utc)]

# Tipos de entrada (limites iguais aos das colunas do banco).
NomeTexto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
EmailTexto = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=255,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    ),
]
# Login e e-mail sao gravados em minusculas: a unicidade nao diferencia maiusculas.
LoginTexto = Annotated[
    str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=50)
]
SenhaTexto = Annotated[str, StringConstraints(min_length=6, max_length=128)]


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    IDUsuario: int
    Nome: str
    Email: str
    Login: str
    Perfil: PerfilUsuario
    Ativo: bool
    CriadoEm: DataUtc


class NovoUsuarioBase(BaseModel):
    """Campos comuns de cadastro (o perfil e definido pelo service, nunca pelo cliente)."""

    Nome: NomeTexto
    Email: EmailTexto
    Login: LoginTexto
    Senha: SenhaTexto


class EscritorCreateRequest(NovoUsuarioBase):
    """Corpo de POST /escritores (cadastro de escritor pelo BackOffice)."""
