"""Excecoes de dominio. Os services lancam estas classes e nunca conhecem HTTP;
o status de cada uma e definido em errors/tratador_de_erros.py."""


class ErroDeNegocio(Exception):
    """Classe-base. `mensagem` e o texto legivel devolvido em {"detail": ...}."""

    mensagem_padrao = "Erro ao processar a requisição."

    def __init__(self, mensagem: str | None = None) -> None:
        self.mensagem = mensagem or self.mensagem_padrao
        super().__init__(self.mensagem)


class NaoAutenticado(ErroDeNegocio):
    """401: sem token, token invalido/expirado ou credenciais erradas."""

    mensagem_padrao = "Não autenticado. Faça login para continuar."


class SemPermissao(ErroDeNegocio):
    """403: o perfil nao pode executar a acao ou usuario inativo."""

    mensagem_padrao = "Você não tem permissão para realizar esta ação."


class NaoEncontrado(ErroDeNegocio):
    """404: recurso inexistente ou oculto para quem pediu."""

    mensagem_padrao = "Recurso não encontrado."


class RegraViolada(ErroDeNegocio):
    """400: regra de negocio violada (ex.: login ou e-mail ja cadastrado)."""

    mensagem_padrao = "A requisição viola uma regra de negócio."


class DadosInvalidos(ErroDeNegocio):
    """422: dados invalidos (ex.: menos de 3 imagens, arquivo invalido)."""

    mensagem_padrao = "Os dados enviados são inválidos."
