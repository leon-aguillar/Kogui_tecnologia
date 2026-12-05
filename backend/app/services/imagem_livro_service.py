"""Imagens do livro: interpreta `Ordem`, valida e salva as novas, remove as
retiradas e regrava a ordem de 1 a N. Nao conhece HTTP."""
import json
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.errors.excecoes import DadosInvalidos, RegraViolada
from app.models.imagem_livro import ImagemLivro
from app.models.livro import Livro
from app.repositories.imagem_livro_repository import ImagemLivroRepository
from app.storage.salvar_imagem import apagar_imagem, salvar_imagem
from app.storage.validar_imagem import ArquivoEnviado, validar_imagem

MINIMO_IMAGENS = 3


@dataclass(frozen=True)
class ItemExistente:
    imagem: ImagemLivro


@dataclass(frozen=True)
class ItemNovo:
    arquivo: ArquivoEnviado
    extensao: str


@dataclass(frozen=True)
class PlanoImagens:
    """Lista final de imagens, na ordem de exibicao, e as imagens existentes a remover."""

    itens: list[ItemExistente | ItemNovo]
    removidas: list[ImagemLivro]


class ImagemLivroService:
    def __init__(self, db: Session) -> None:
        self.imagens = ImagemLivroRepository(db)

    # ----- planejamento (nao grava nada) -----

    def montar_plano(
        self,
        existentes: list[ImagemLivro],
        ordem_json: str | None,
        arquivos: list[ArquivoEnviado],
    ) -> PlanoImagens:
        """Monta e valida a lista final. Ordem mal formada -> 400; arquivo invalido ou
        menos de 3 imagens -> 422."""
        itens = self._interpretar_ordem(existentes, ordem_json, arquivos)

        # Valida o tipo e o tamanho de cada arquivo novo.
        itens = [
            ItemNovo(arquivo=i.arquivo, extensao=validar_imagem(i.arquivo))
            if isinstance(i, ItemNovo)
            else i
            for i in itens
        ]

        if len(itens) < MINIMO_IMAGENS:
            raise DadosInvalidos(f"O livro precisa ter no mínimo {MINIMO_IMAGENS} imagens.")

        mantidas = {i.imagem.IDImagemLivro for i in itens if isinstance(i, ItemExistente)}
        removidas = [e for e in existentes if e.IDImagemLivro not in mantidas]
        return PlanoImagens(itens=itens, removidas=removidas)

    def _interpretar_ordem(
        self,
        existentes: list[ImagemLivro],
        ordem_json: str | None,
        arquivos: list[ArquivoEnviado],
    ) -> list[ItemExistente | ItemNovo]:
        por_id = {e.IDImagemLivro: e for e in existentes}

        # Sem Ordem: mantem as existentes (na ordem atual) e acrescenta as novas na ordem enviada.
        # No POST nao ha existentes, entao todas as novas entram na ordem enviada.
        if ordem_json is None:
            atuais = sorted(existentes, key=lambda e: e.Ordem)
            return [ItemExistente(e) for e in atuais] + [ItemNovo(a, "") for a in arquivos]

        try:
            tokens = json.loads(ordem_json)
        except (ValueError, TypeError) as erro:
            raise RegraViolada("O campo Ordem não é um JSON válido.") from erro
        if not isinstance(tokens, list) or not all(isinstance(t, str) for t in tokens):
            raise RegraViolada('O campo Ordem deve ser uma lista de textos, ex.: ["existente:12","nova:0"].')

        itens: list[ItemExistente | ItemNovo] = []
        vistos: set[str] = set()
        indices_novos: set[int] = set()
        for token in tokens:
            tipo, _, valor = token.partition(":")
            if token in vistos:
                raise RegraViolada(f'O campo Ordem repete o item "{token}".')
            vistos.add(token)
            if not valor.isdigit():
                raise RegraViolada(f'Item inválido em Ordem: "{token}".')
            numero = int(valor)

            if tipo == "existente":
                if numero not in por_id:
                    raise RegraViolada(f'A imagem "{token}" não pertence a este livro.')
                itens.append(ItemExistente(por_id[numero]))
            elif tipo == "nova":
                if numero >= len(arquivos):
                    raise RegraViolada(f'Não há arquivo enviado para "{token}".')
                indices_novos.add(numero)
                itens.append(ItemNovo(arquivos[numero], ""))
            else:
                raise RegraViolada(f'Item inválido em Ordem: "{token}".')

        if indices_novos != set(range(len(arquivos))):
            raise RegraViolada("Há arquivos enviados que não aparecem no campo Ordem.")
        return itens

    # ----- aplicacao (grava arquivos e altera o livro na sessao) -----

    def aplicar(self, livro: Livro, plano: PlanoImagens) -> list[str]:
        """Salva os arquivos novos, tira as imagens removidas e regrava Ordem de 1 a N.

        Devolve os Caminhos dos arquivos novos, para o chamador apagar do disco se o
        commit falhar. O commit e feito pelo LivroService."""
        novos: list[str] = []
        try:
            for item in plano.itens:
                if isinstance(item, ItemNovo):
                    novos.append(salvar_imagem(item.arquivo.conteudo, item.extensao))
        except Exception:
            self.descartar_arquivos(novos)
            raise

        for imagem in plano.removidas:
            self.imagens.remover(livro, imagem)

        caminhos = iter(novos)
        for posicao, item in enumerate(plano.itens, start=1):
            if isinstance(item, ItemExistente):
                item.imagem.Ordem = posicao
            else:
                self.imagens.adicionar(livro, caminho=next(caminhos), ordem=posicao)
        return novos

    @staticmethod
    def descartar_arquivos(caminhos: list[str]) -> None:
        for caminho in caminhos:
            apagar_imagem(caminho)
