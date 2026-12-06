"""Autenticacao: cadastro de leitor, login, tokens e padrao de erros."""
import pytest

from app.access_token.jwt_token import criar_token
from app.database.connection import SessionLocal
from app.models.perfil_usuario import PerfilUsuario
from app.repositories.usuario_repository import UsuarioRepository


def payload_cadastro(**alteracoes) -> dict:
    dados = {"Nome": "Maria Leitora", "Email": "maria@teste.com", "Login": "maria", "Senha": "senha123"}
    dados.update(alteracoes)
    return dados


# ----------------------------------------------------------------- cadastro de leitor


def test_cadastro_cria_leitor_sem_expor_senha(client):
    resposta = client.post("/auth/cadastro", json=payload_cadastro())

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["Perfil"] == "LEITOR"
    assert corpo["Ativo"] is True
    assert isinstance(corpo["IDUsuario"], int)
    assert "SenhaHash" not in corpo and "Senha" not in corpo


def test_cadastro_grava_senha_com_hash_bcrypt(client):
    client.post("/auth/cadastro", json=payload_cadastro())

    with SessionLocal() as db:
        usuario = UsuarioRepository(db).buscar_por_login("maria")
    assert usuario.SenhaHash != "senha123"
    assert usuario.SenhaHash.startswith("$2")


def test_cadastro_ignora_perfil_enviado_pelo_cliente(client):
    resposta = client.post("/auth/cadastro", json=payload_cadastro(Perfil="BACKOFFICE"))

    assert resposta.status_code == 201
    assert resposta.json()["Perfil"] == "LEITOR"


def test_cadastro_normaliza_login_e_email(client):
    resposta = client.post(
        "/auth/cadastro", json=payload_cadastro(Login="  Maria  ", Email="MARIA@Teste.com")
    )

    assert resposta.status_code == 201
    assert resposta.json()["Login"] == "maria"
    assert resposta.json()["Email"] == "maria@teste.com"


@pytest.mark.parametrize(
    "alteracoes",
    [
        {"Login": "maria", "Email": "outro@teste.com"},  # mesmo login
        {"Login": "outra", "Email": "maria@teste.com"},  # mesmo e-mail
        {"Login": "MARIA", "Email": "outro@teste.com"},  # login igual, outra caixa
        {"Login": "outra", "Email": "MARIA@TESTE.COM"},  # e-mail igual, outra caixa
    ],
)
def test_cadastro_com_login_ou_email_repetido_retorna_400(client, alteracoes):
    client.post("/auth/cadastro", json=payload_cadastro())

    resposta = client.post("/auth/cadastro", json=payload_cadastro(**alteracoes))

    assert resposta.status_code == 400
    assert isinstance(resposta.json()["detail"], str)


@pytest.mark.parametrize(
    "alteracoes",
    [{"Nome": ""}, {"Email": "sem-arroba"}, {"Login": ""}, {"Senha": "123"}],
)
def test_cadastro_com_campos_invalidos_retorna_422(client, alteracoes):
    resposta = client.post("/auth/cadastro", json=payload_cadastro(**alteracoes))

    assert resposta.status_code == 422


def test_cadastro_sem_corpo_retorna_422(client):
    assert client.post("/auth/cadastro", json={}).status_code == 422


# ----------------------------------------------------------------- login


def test_login_devolve_token_e_usuario_sem_senha(client, leitor):
    resposta = client.post("/auth/login", json={"Login": leitor.login, "Senha": leitor.senha})

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["token_type"] == "bearer"
    assert corpo["access_token"]
    assert corpo["usuario"]["Login"] == leitor.login
    assert corpo["usuario"]["Perfil"] == "LEITOR"
    assert "SenhaHash" not in corpo["usuario"]


def test_token_do_login_funciona_nas_rotas_protegidas(client, leitor):
    token = client.post(
        "/auth/login", json={"Login": leitor.login, "Senha": leitor.senha}
    ).json()["access_token"]

    resposta = client.get("/favoritos", headers={"Authorization": f"Bearer {token}"})

    assert resposta.status_code == 200


def test_login_nao_diferencia_maiusculas(client, leitor):
    resposta = client.post("/auth/login", json={"Login": leitor.login.upper(), "Senha": leitor.senha})

    assert resposta.status_code == 200


def test_login_com_senha_errada_retorna_401(client, leitor):
    resposta = client.post("/auth/login", json={"Login": leitor.login, "Senha": "errada"})

    assert resposta.status_code == 401


def test_login_inexistente_retorna_401_com_a_mesma_mensagem(client, leitor):
    senha_errada = client.post("/auth/login", json={"Login": leitor.login, "Senha": "errada"})
    inexistente = client.post("/auth/login", json={"Login": "nao-existe", "Senha": "qualquer"})

    assert inexistente.status_code == 401
    assert inexistente.json()["detail"] == senha_errada.json()["detail"]


def test_login_de_usuario_inativo_com_senha_correta_retorna_403(client, criar_usuario):
    inativo = criar_usuario(PerfilUsuario.LEITOR, ativo=False)

    resposta = client.post("/auth/login", json={"Login": inativo.login, "Senha": inativo.senha})

    assert resposta.status_code == 403


def test_login_de_usuario_inativo_com_senha_errada_retorna_401(client, criar_usuario):
    inativo = criar_usuario(PerfilUsuario.LEITOR, ativo=False)

    resposta = client.post("/auth/login", json={"Login": inativo.login, "Senha": "errada"})

    assert resposta.status_code == 401  # nao revela que a conta existe/esta inativa


def test_login_sem_campos_retorna_422(client):
    assert client.post("/auth/login", json={}).status_code == 422


# ----------------------------------------------------------------- tokens


def test_rota_protegida_sem_token_retorna_401_com_cabecalho_bearer(client):
    resposta = client.get("/favoritos")

    assert resposta.status_code == 401
    assert resposta.headers["www-authenticate"] == "Bearer"
    assert isinstance(resposta.json()["detail"], str)


def test_esquema_de_autorizacao_diferente_de_bearer_retorna_401(client):
    resposta = client.get("/favoritos", headers={"Authorization": "Basic abc123"})

    assert resposta.status_code == 401


def test_token_invalido_retorna_401(client):
    resposta = client.get("/favoritos", headers={"Authorization": "Bearer isto-nao-e-um-jwt"})

    assert resposta.status_code == 401


def test_token_expirado_retorna_401(client, leitor):
    expirado = criar_token(leitor.id, "LEITOR", expira_em_minutos=-1)

    resposta = client.get("/favoritos", headers={"Authorization": f"Bearer {expirado}"})

    assert resposta.status_code == 401


def test_token_com_assinatura_adulterada_retorna_401(client, leitor):
    cabecalho, corpo, assinatura = leitor.token.split(".")
    troca = "A" if assinatura[0] != "A" else "B"
    adulterado = ".".join([cabecalho, corpo, troca + assinatura[1:]])

    resposta = client.get("/favoritos", headers={"Authorization": f"Bearer {adulterado}"})

    assert resposta.status_code == 401


def test_token_de_usuario_inexistente_retorna_401(client):
    token = criar_token(99999, "LEITOR")

    resposta = client.get("/favoritos", headers={"Authorization": f"Bearer {token}"})

    assert resposta.status_code == 401


def test_token_de_usuario_inativo_retorna_403(client, criar_usuario):
    inativo = criar_usuario(PerfilUsuario.LEITOR, ativo=False)

    resposta = client.get("/favoritos", headers=inativo.headers)

    assert resposta.status_code == 403


def test_perfil_gravado_no_token_nao_concede_permissao(client, leitor):
    """O perfil que vale e o do banco, nao o declarado dentro do token."""
    token_falso = criar_token(leitor.id, "BACKOFFICE")

    resposta = client.get("/escritores", headers={"Authorization": f"Bearer {token_falso}"})

    assert resposta.status_code == 403


PROTEGIDOS = [
    ("get", "/meus-livros"),
    ("get", "/publicacoes"),
    ("get", "/escritores"),
    ("post", "/escritores"),
    ("post", "/livros"),
    ("put", "/livros/1"),
    ("patch", "/livros/1/visibilidade"),
    ("get", "/favoritos"),
    ("put", "/favoritos/1"),
    ("delete", "/favoritos/1"),
]


@pytest.mark.parametrize("metodo,url", PROTEGIDOS)
def test_todo_endpoint_protegido_exige_token(client, metodo, url):
    resposta = getattr(client, metodo)(url)

    assert resposta.status_code == 401


# ----------------------------------------------------------------- padrao de erros e documentacao


def test_rota_inexistente_retorna_404_no_formato_padrao(client):
    resposta = client.get("/rota-que-nao-existe")

    assert resposta.status_code == 404
    assert isinstance(resposta.json()["detail"], str)


def test_swagger_e_openapi_estao_expostos(client):
    assert client.get("/docs").status_code == 200
    esquema = client.get("/openapi.json")
    assert esquema.status_code == 200
    assert "/auth/login" in esquema.json()["paths"]
