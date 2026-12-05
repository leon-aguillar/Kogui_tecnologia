"""Regras de negocio de livros (gestao): criar, editar, visibilidade e listagens
do escritor e do BackOffice. Nao conhece HTTP."""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.database.base import agora_utc
from app.errors.excecoes import DadosInvalidos, NaoEncontrado, SemPermissao
from app.models.livro import Livro
from app.models.perfil_usuario import PerfilUsuario
from app.models.usuario import Usuario
from app.repositories.livro_repository import LivroRepository
from app.services.imagem_livro_service import ImagemLivroService
from app.services.livro_permissao import pode_editar, pode_ver
from app.storage.validar_imagem import ArquivoEnviado


@dataclass(frozen=True)
class DadosLivro:
    """Conteudo do formulario de livro, ja lido da requisicao."""

    nome: str
    descricao: str
    disponivel: bool | None = None  # None: no POST vale True; no PUT mantem o valor atual
    ordem: str | None = None
    arquivos: list[ArquivoEnviado] = field(default_factory=list)


class LivroService:
    def __init__(self, db: Session) -> None:
        self.livros = LivroRepository(db)
        self.imagens = ImagemLivroService(db)

    # ----- criar e editar -----

    def criar(self, autor: Usuario, dados: DadosLivro) -> Livro:
        if autor.Perfil != PerfilUsuario.ESCRITOR:
            raise SemPermissao("Apenas escritores podem publicar livros.")
        nome, descricao = self._textos_obrigatorios(dados)

        plano = self.imagens.montar_plano([], dados.ordem, dados.arquivos)

        livro = Livro(
            Nome=nome,
            Descricao=descricao,
            Disponivel=True if dados.disponivel is None else dados.disponivel,
            IDUsuario=autor.IDUsuario,
        )
        self._gravar(livro, plano, novo=True)
        return livro

    def editar(self, usuario: Usuario, id_livro: int, dados: DadosLivro) -> Livro:
        livro = self._obter_editavel(usuario, id_livro)
        nome, descricao = self._textos_obrigatorios(dados)

        plano = self.imagens.montar_plano(list(livro.imagens), dados.ordem, dados.arquivos)

        livro.Nome = nome
        livro.Descricao = descricao
        if dados.disponivel is not None:
            livro.Disponivel = dados.disponivel
        livro.AtualizadoEm = agora_utc()  # tambem quando so as imagens mudam
        self._gravar(livro, plano, novo=False)
        return livro

    def alterar_visibilidade(self, usuario: Usuario, id_livro: int, disponivel: bool) -> Livro:
        livro = self._obter_editavel(usuario, id_livro)
        livro.Disponivel = disponivel
        livro.AtualizadoEm = agora_utc()
        try:
            self.livros.confirmar()
        except Exception:
            self.livros.desfazer()
            raise
        self.livros.atualizar(livro)
        return livro

    # ----- listagens -----

    def listar_meus(self, escritor: Usuario, *, page: int, page_size: int) -> tuple[list[Livro], int]:
        """Livros do proprio escritor, inclusive os indisponiveis."""
        itens = self.livros.listar_do_autor(
            escritor.IDUsuario, limit=page_size, offset=(page - 1) * page_size
        )
        return itens, self.livros.contar_do_autor(escritor.IDUsuario)

    def listar_publicacoes(
        self, *, page: int, page_size: int, autor: str | None, disponivel: bool | None
    ) -> tuple[list[Livro], int]:
        """Todos os livros da plataforma (uso do BackOffice)."""
        itens = self.livros.listar_todos(
            autor=autor.strip() if autor else None,
            disponivel=disponivel,
            limit=page_size,
            offset=(page - 1) * page_size,
        )
        total = self.livros.contar_todos(
            autor=autor.strip() if autor else None, disponivel=disponivel
        )
        return itens, total

    # ----- catalogo publico -----

    def listar_publicos(
        self,
        *,
        page: int,
        page_size: int,
        nome: str | None,
        autor: str | None,
        busca: str | None,
    ) -> tuple[list[Livro], int]:
        """Catalogo publico: so livros disponiveis, mais recentes primeiro."""
        filtros = {"nome": self._texto(nome), "autor": self._texto(autor), "busca": self._texto(busca)}
        itens = self.livros.listar_publicos(
            **filtros, limit=page_size, offset=(page - 1) * page_size
        )
        return itens, self.livros.contar_publicos(**filtros)

    def obter(self, usuario: Usuario | None, id_livro: int) -> Livro:
        """Detalhe do livro. Indisponivel so para o dono ou o BackOffice; para os
        demais responde 404, sem revelar que o livro existe."""
        livro = self.livros.buscar_por_id(id_livro)
        if livro is None or not pode_ver(usuario, livro):
            raise NaoEncontrado("Livro não encontrado.")
        return livro

    @staticmethod
    def _texto(valor: str | None) -> str | None:
        """Remove espacos das pontas; texto vazio vira None (sem filtro)."""
        valor = valor.strip() if valor else ""
        return valor or None

    # ----- internos -----

    def _obter_editavel(self, usuario: Usuario, id_livro: int) -> Livro:
        livro = self.livros.buscar_por_id(id_livro)
        if livro is None:
            raise NaoEncontrado("Livro não encontrado.")
        if not pode_editar(usuario, livro):
            raise SemPermissao("Você não pode alterar este livro.")
        return livro

    @staticmethod
    def _textos_obrigatorios(dados: DadosLivro) -> tuple[str, str]:
        nome = dados.nome.strip()
        descricao = dados.descricao.strip()
        if not nome:
            raise DadosInvalidos("O nome do livro é obrigatório.")
        if not descricao:
            raise DadosInvalidos("A descrição do livro é obrigatória.")
        return nome, descricao

    def _gravar(self, livro: Livro, plano, *, novo: bool) -> None:
        """Aplica o plano de imagens e confirma. Se o commit falhar, desfaz tudo e
        apaga os arquivos novos; se der certo, apaga do disco as imagens removidas."""
        caminhos_removidos = [i.Caminho for i in plano.removidas]
        novos = self.imagens.aplicar(livro, plano)
        try:
            if novo:
                self.livros.adicionar(livro)
            self.livros.confirmar()
        except Exception:
            self.livros.desfazer()
            self.imagens.descartar_arquivos(novos)
            raise
        self.livros.atualizar(livro)
        self.imagens.descartar_arquivos(caminhos_removidos)
