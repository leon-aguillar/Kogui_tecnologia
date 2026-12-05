"""Importa todos os models para que o Alembic os enxergue em Base.metadata."""
from app.models.favorito import Favorito
from app.models.imagem_livro import ImagemLivro
from app.models.livro import Livro
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario

__all__ = ["Favorito", "ImagemLivro", "Livro", "PerfilUsuario", "Usuario"]
