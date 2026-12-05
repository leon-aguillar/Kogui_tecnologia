"""Quem pode ver e quem pode editar um livro. Funcoes puras, sem banco e sem HTTP."""
from app.models.livro import Livro
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario


def pode_editar(usuario: Usuario, livro: Livro) -> bool:
    """BACKOFFICE edita qualquer livro; ESCRITOR so os proprios; LEITOR nunca."""
    if usuario.Perfil == PerfilUsuario.BACKOFFICE:
        return True
    return usuario.Perfil == PerfilUsuario.ESCRITOR and livro.IDUsuario == usuario.IDUsuario


def pode_ver(usuario: Usuario | None, livro: Livro) -> bool:
    """Disponivel: todos veem. Indisponivel: so o dono ou o BACKOFFICE."""
    if livro.Disponivel:
        return True
    if usuario is None:
        return False
    return pode_editar(usuario, livro)
