"""Escritores: cadastro e listagem (exclusivos do BackOffice)."""
import pytest

from app.models.perfil_usuario import PerfilUsuario


def payload_escritor(**alteracoes) -> dict:
    dados = {"Nome": "Nova Escritora", "Email": "nova@teste.com", "Login": "nova", "Senha": "senha123"}
    dados.update(alteracoes)
    return dados


# ----------------------------------------------------------------- cadastro


def test_backoffice_cadastra_escritor(client, backoffice):
    resposta = client.post("/escritores", headers=backoffice.headers, json=payload_escritor())

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["Perfil"] == "ESCRITOR"
    assert corpo["Login"] == "nova"
    assert corpo["Ativo"] is True
    assert "SenhaHash" not in corpo and "Senha" not in corpo


def test_cadastro_ignora_perfil_enviado_pelo_cliente(client, backoffice):
    resposta = client.post(
        "/escritores", headers=backoffice.headers, json=payload_escritor(Perfil="BACKOFFICE")
    )

    assert resposta.status_code == 201
    assert resposta.json()["Perfil"] == "ESCRITOR"


def test_escritor_cadastrado_consegue_entrar_e_publicar(client, backoffice, enviar_imagens):
    client.post("/escritores", headers=backoffice.headers, json=payload_escritor())

    login = client.post("/auth/login", json={"Login": "nova", "Senha": "senha123"})
    assert login.status_code == 200
    assert login.json()["usuario"]["Perfil"] == "ESCRITOR"

    token = login.json()["access_token"]
    livro = client.post(
        "/livros",
        headers={"Authorization": f"Bearer {token}"},
        data={"Nome": "Primeiro livro", "Descricao": "Descrição"},
        files=enviar_imagens(3),
    )
    assert livro.status_code == 201


@pytest.mark.parametrize(
    "alteracoes",
    [
        {"Login": "nova", "Email": "outro@teste.com"},
        {"Login": "outro", "Email": "nova@teste.com"},
        {"Login": "NOVA", "Email": "outro@teste.com"},
    ],
)
def test_cadastro_com_login_ou_email_repetido_retorna_400(client, backoffice, alteracoes):
    client.post("/escritores", headers=backoffice.headers, json=payload_escritor())

    resposta = client.post(
        "/escritores", headers=backoffice.headers, json=payload_escritor(**alteracoes)
    )

    assert resposta.status_code == 400


def test_cadastro_com_login_de_leitor_existente_retorna_400(client, backoffice, leitor):
    resposta = client.post(
        "/escritores",
        headers=backoffice.headers,
        json=payload_escritor(Login=leitor.login, Email="diferente@teste.com"),
    )

    assert resposta.status_code == 400


@pytest.mark.parametrize(
    "alteracoes",
    [{"Nome": ""}, {"Email": "invalido"}, {"Login": ""}, {"Senha": "123"}],
)
def test_cadastro_com_campos_invalidos_retorna_422(client, backoffice, alteracoes):
    resposta = client.post(
        "/escritores", headers=backoffice.headers, json=payload_escritor(**alteracoes)
    )

    assert resposta.status_code == 422


# ----------------------------------------------------------------- listagem


def test_listagem_so_traz_escritores_paginados_do_mais_recente_ao_mais_antigo(
    client, backoffice, leitor, criar_usuario
):
    criar_usuario(PerfilUsuario.ESCRITOR, login="primeiro")
    criar_usuario(PerfilUsuario.ESCRITOR, login="segundo")
    criar_usuario(PerfilUsuario.ESCRITOR, login="terceiro")

    pagina1 = client.get("/escritores?page=1&page_size=2", headers=backoffice.headers)
    pagina2 = client.get("/escritores?page=2&page_size=2", headers=backoffice.headers)

    assert pagina1.status_code == 200
    corpo1 = pagina1.json()
    assert corpo1["total"] == 3  # leitor e backoffice nao entram
    assert corpo1["page"] == 1 and corpo1["page_size"] == 2
    assert [e["Login"] for e in corpo1["items"]] == ["terceiro", "segundo"]
    assert [e["Login"] for e in pagina2.json()["items"]] == ["primeiro"]
    assert all(e["Perfil"] == "ESCRITOR" for e in corpo1["items"] + pagina2.json()["items"])
    assert all("SenhaHash" not in e for e in corpo1["items"])


@pytest.mark.parametrize("consulta", ["page=0", "page_size=0", "page_size=51"])
def test_listagem_com_paginacao_invalida_retorna_422(client, backoffice, consulta):
    resposta = client.get(f"/escritores?{consulta}", headers=backoffice.headers)

    assert resposta.status_code == 422


# ----------------------------------------------------------------- autorizacao por perfil


def test_sem_token_retorna_401(client):
    assert client.get("/escritores").status_code == 401
    assert client.post("/escritores", json=payload_escritor()).status_code == 401


@pytest.mark.parametrize("quem", ["leitor", "escritor"])
def test_outros_perfis_recebem_403(client, request, quem):
    usuario = request.getfixturevalue(quem)

    assert client.get("/escritores", headers=usuario.headers).status_code == 403
    assert client.post("/escritores", headers=usuario.headers, json=payload_escritor()).status_code == 403
