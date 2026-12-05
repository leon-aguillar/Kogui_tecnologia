"""Autorizacao por perfil: exigir_perfil("ESCRITOR", "BACKOFFICE") -> 403 se nao couber."""
from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from app.dependencies.usuario_logado import usuario_logado
from app.errors.excecoes import SemPermissao
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario


def exigir_perfil(*perfis: PerfilUsuario | str) -> Callable[..., Usuario]:
    """Cria uma dependencia que so deixa passar usuarios dos perfis informados.

    Uso: `usuario: Usuario = Depends(exigir_perfil("ESCRITOR", "BACKOFFICE"))`
    Sem token -> 401 (vem de usuario_logado); perfil nao permitido -> 403.
    """
    permitidos = {PerfilUsuario(p) for p in perfis}

    def verificar(usuario: Annotated[Usuario, Depends(usuario_logado)]) -> Usuario:
        if usuario.Perfil not in permitidos:
            raise SemPermissao()
        return usuario

    return verificar
