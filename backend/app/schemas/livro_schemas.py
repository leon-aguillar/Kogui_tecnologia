"""Schemas de Livro (respostas e corpo de visibilidade)."""
from pydantic import BaseModel, ConfigDict

from app.models.livro import Livro
from app.schemas.usuario_schemas import DataUtc


class ImagemLivroResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    IDImagemLivro: int
    IDLivro: int
    Caminho: str
    Ordem: int


class LivroResponse(BaseModel):
    IDLivro: int
    Nome: str
    Descricao: str
    Disponivel: bool
    IDUsuario: int
    AutorNome: str
    Imagens: list[ImagemLivroResponse]
    CriadoEm: DataUtc
    AtualizadoEm: DataUtc

    @classmethod
    def de_livro(cls, livro: Livro) -> "LivroResponse":
        """Monta a resposta a partir do model (AutorNome vem do escritor; imagens por Ordem)."""
        return cls(
            IDLivro=livro.IDLivro,
            Nome=livro.Nome,
            Descricao=livro.Descricao,
            Disponivel=livro.Disponivel,
            IDUsuario=livro.IDUsuario,
            AutorNome=livro.autor.Nome,
            Imagens=[
                ImagemLivroResponse.model_validate(i)
                for i in sorted(livro.imagens, key=lambda i: i.Ordem)
            ],
            CriadoEm=livro.CriadoEm,
            AtualizadoEm=livro.AtualizadoEm,
        )


class VisibilidadeRequest(BaseModel):
    Disponivel: bool
