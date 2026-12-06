"""Favoritos: somente LEITOR; favoritar e desfavoritar sao idempotentes."""
import pytest

from app.database.connection import SessionLocal
from app.models.favorito import Favorito


def contar_favoritos() -> int:
    with SessionLocal() as db:
        return db.query(Favorito).count()


def test_leitor_favorita_e_ve_o_livro_na_lista(client, leitor, escritor, novo_livro):
    livro = novo_livro(escritor, "Favorito")

    resposta = client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    assert resposta.status_code == 204
    assert resposta.content == b""
    lista = client.get("/favoritos", headers=leitor.headers)
    assert lista.status_code == 200
    assert isinstance(lista.json(), list)  # array simples, sem paginacao
    assert [l["IDLivro"] for l in lista.json()] == [livro["IDLivro"]]
    assert lista.json()[0]["AutorNome"] == escritor.nome
    assert len(lista.json()[0]["Imagens"]) == 3


def test_favoritar_duas_vezes_nao_da_erro_nem_duplica(client, leitor, escritor, novo_livro):
    livro = novo_livro(escritor)

    primeira = client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)
    segunda = client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    assert primeira.status_code == segunda.status_code == 204
    assert len(client.get("/favoritos", headers=leitor.headers).json()) == 1
    assert contar_favoritos() == 1


def test_desfavoritar_remove_da_lista_e_e_idempotente(client, leitor, escritor, novo_livro):
    livro = novo_livro(escritor)
    client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    primeira = client.delete(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)
    segunda = client.delete(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    assert primeira.status_code == segunda.status_code == 204
    assert client.get("/favoritos", headers=leitor.headers).json() == []
    assert contar_favoritos() == 0


def test_desfavoritar_livro_que_nunca_foi_favoritado_retorna_204(client, leitor, escritor, novo_livro):
    livro = novo_livro(escritor)

    assert client.delete(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers).status_code == 204


def test_lista_vem_do_favoritado_mais_recente_para_o_mais_antigo(client, leitor, escritor, novo_livro):
    primeiro = novo_livro(escritor, "Primeiro")
    segundo = novo_livro(escritor, "Segundo")
    client.put(f"/favoritos/{primeiro['IDLivro']}", headers=leitor.headers)
    client.put(f"/favoritos/{segundo['IDLivro']}", headers=leitor.headers)

    nomes = [l["Nome"] for l in client.get("/favoritos", headers=leitor.headers).json()]

    assert nomes == ["Segundo", "Primeiro"]


def test_favoritos_sao_separados_por_leitor(client, leitor, outro_leitor, escritor, novo_livro):
    livro = novo_livro(escritor)
    client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    assert len(client.get("/favoritos", headers=leitor.headers).json()) == 1
    assert client.get("/favoritos", headers=outro_leitor.headers).json() == []


def test_favoritar_livro_indisponivel_retorna_404(client, leitor, escritor, novo_livro):
    oculto = novo_livro(escritor, disponivel=False)

    resposta = client.put(f"/favoritos/{oculto['IDLivro']}", headers=leitor.headers)

    assert resposta.status_code == 404
    assert contar_favoritos() == 0


def test_favoritar_livro_inexistente_retorna_404(client, leitor):
    assert client.put("/favoritos/99999", headers=leitor.headers).status_code == 404


def test_livro_favoritado_que_ficou_oculto_some_da_lista_mas_pode_ser_removido(
    client, leitor, escritor, novo_livro
):
    livro = novo_livro(escritor)
    client.put(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers)

    client.patch(f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": False})
    assert client.get("/favoritos", headers=leitor.headers).json() == []

    # o leitor ainda consegue limpar o favorito, e se o livro voltar ele reaparece enquanto nao for removido
    client.patch(f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": True})
    assert len(client.get("/favoritos", headers=leitor.headers).json()) == 1

    client.patch(f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": False})
    assert client.delete(f"/favoritos/{livro['IDLivro']}", headers=leitor.headers).status_code == 204
    assert contar_favoritos() == 0


def test_id_nao_numerico_retorna_422(client, leitor):
    assert client.put("/favoritos/abc", headers=leitor.headers).status_code == 422


# ----------------------------------------------------------------- autorizacao por perfil


@pytest.mark.parametrize("metodo", ["get", "put", "delete"])
def test_sem_token_retorna_401(client, metodo):
    url = "/favoritos" if metodo == "get" else "/favoritos/1"

    assert getattr(client, metodo)(url).status_code == 401


@pytest.mark.parametrize("quem", ["escritor", "backoffice"])
def test_somente_leitor_tem_favoritos(client, request, quem):
    usuario = request.getfixturevalue(quem)

    assert client.get("/favoritos", headers=usuario.headers).status_code == 403
    assert client.put("/favoritos/1", headers=usuario.headers).status_code == 403
    assert client.delete("/favoritos/1", headers=usuario.headers).status_code == 403
