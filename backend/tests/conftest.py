"""Configuracao dos testes: banco SQLite temporario, uploads temporarios e fixtures
de usuario/token por perfil.

IMPORTANTE: as variaveis de ambiente abaixo sao definidas ANTES de importar a
aplicacao, para que os testes nunca toquem em backend/kogui.db nem em backend/uploads/.
"""
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

_PASTA_TESTES = Path(tempfile.mkdtemp(prefix="kogui_testes_"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_PASTA_TESTES / 'teste.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_PASTA_TESTES / "uploads")
os.environ["JWT_SECRET"] = "segredo-somente-para-testes"
os.environ["JWT_EXPIRE_MINUTES"] = "60"
os.environ["CORS_ORIGINS"] = "http://localhost:4200"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.models  # noqa: E402,F401  (registra as tabelas em Base.metadata)
from app.access_token.jwt_token import criar_token  # noqa: E402
from app.config.settings import get_settings  # noqa: E402
from app.database.base import Base  # noqa: E402
from app.database.connection import SessionLocal, engine  # noqa: E402
from app.main import app as aplicacao  # noqa: E402
from app.models.perfil_usuario import PerfilUsuario  # noqa: E402
from app.repositories.usuario_repository import UsuarioRepository  # noqa: E402
from app.security.password_hash import gerar_hash  # noqa: E402

# Trava de seguranca: cada teste recria as tabelas, entao o banco TEM de ser o temporario.
assert "kogui_testes_" in (engine.url.database or ""), "Os testes devem usar o banco temporario."

SENHA = "senha-de-teste"


@dataclass(frozen=True)
class UsuarioTeste:
    id: int
    nome: str
    email: str
    login: str
    senha: str
    perfil: PerfilUsuario
    token: str

    @property
    def headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}


# ----------------------------------------------------------------- infraestrutura


@pytest.fixture(scope="session", autouse=True)
def _limpeza_final():
    yield
    engine.dispose()
    shutil.rmtree(_PASTA_TESTES, ignore_errors=True)


@pytest.fixture(autouse=True)
def banco_limpo():
    """Antes de cada teste: tabelas vazias e pasta de uploads vazia."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    pasta = get_settings().upload_path
    pasta.mkdir(parents=True, exist_ok=True)
    for arquivo in pasta.iterdir():
        if arquivo.is_file():
            arquivo.unlink()
    yield
    engine.dispose()


@pytest.fixture
def client():
    with TestClient(aplicacao) as cliente:
        yield cliente


@pytest.fixture
def pasta_uploads() -> Path:
    return get_settings().upload_path


@pytest.fixture(scope="session")
def hash_da_senha() -> str:
    """O bcrypt e lento de proposito; calculamos uma vez e reaproveitamos nos usuarios."""
    return gerar_hash(SENHA)


# ----------------------------------------------------------------- usuarios e tokens


@pytest.fixture
def criar_usuario(hash_da_senha):
    contador = {"n": 0}

    def _criar(
        perfil: PerfilUsuario,
        *,
        login: str | None = None,
        nome: str | None = None,
        ativo: bool = True,
    ) -> UsuarioTeste:
        contador["n"] += 1
        login = login or f"{perfil.value.lower()}{contador['n']}"
        nome = nome or f"Nome {login}"
        email = f"{login}@teste.com"
        with SessionLocal() as db:
            usuario = UsuarioRepository(db).criar(
                nome=nome, email=email, login=login, senha_hash=hash_da_senha, perfil=perfil
            )
            if not ativo:
                usuario.Ativo = False
                db.commit()
            id_usuario = usuario.IDUsuario
        return UsuarioTeste(
            id=id_usuario,
            nome=nome,
            email=email,
            login=login,
            senha=SENHA,
            perfil=perfil,
            token=criar_token(id_usuario, perfil.value),
        )

    return _criar


@pytest.fixture
def backoffice(criar_usuario) -> UsuarioTeste:
    return criar_usuario(PerfilUsuario.BACKOFFICE, login="backoffice")


@pytest.fixture
def escritor(criar_usuario) -> UsuarioTeste:
    return criar_usuario(PerfilUsuario.ESCRITOR, login="escritor", nome="Escritor Principal")


@pytest.fixture
def outro_escritor(criar_usuario) -> UsuarioTeste:
    return criar_usuario(PerfilUsuario.ESCRITOR, login="escritor2", nome="Outro Escritor")


@pytest.fixture
def leitor(criar_usuario) -> UsuarioTeste:
    return criar_usuario(PerfilUsuario.LEITOR, login="leitor", nome="Leitor Principal")


@pytest.fixture
def outro_leitor(criar_usuario) -> UsuarioTeste:
    return criar_usuario(PerfilUsuario.LEITOR, login="leitor2", nome="Outro Leitor")


# ----------------------------------------------------------------- imagens e livros


@pytest.fixture
def png():
    """Gera bytes de um 'PNG' com conteudo distinto por numero (a validacao confere a assinatura)."""

    def _png(numero: int = 0, tamanho: int = 64) -> bytes:
        return b"\x89PNG\r\n\x1a\n" + bytes([numero % 256]) * tamanho

    return _png


@pytest.fixture
def enviar_imagens(png):
    """Monta a lista `files` do httpx com `quantidade` imagens (conteudos png(inicio), png(inicio+1)...)."""

    def _montar(quantidade: int, inicio: int = 0) -> list:
        return [
            ("Imagens", (f"imagem{i}.png", png(i), "image/png"))
            for i in range(inicio, inicio + quantidade)
        ]

    return _montar


@pytest.fixture
def novo_livro(client, enviar_imagens):
    """Cria um livro pela API e devolve o JSON da resposta."""

    def _criar(
        autor: UsuarioTeste,
        nome: str = "Livro de teste",
        *,
        disponivel: bool = True,
        imagens: int = 3,
        descricao: str = "Descrição do livro de teste",
    ) -> dict:
        resposta = client.post(
            "/livros",
            headers=autor.headers,
            data={"Nome": nome, "Descricao": descricao, "Disponivel": "true" if disponivel else "false"},
            files=enviar_imagens(imagens),
        )
        assert resposta.status_code == 201, resposta.text
        return resposta.json()

    return _criar


@pytest.fixture
def ler_arquivo(pasta_uploads):
    """Le do disco o arquivo de um Caminho (ex.: 'uploads/abc.png')."""

    def _ler(caminho: str) -> bytes:
        return (pasta_uploads / Path(caminho).name).read_bytes()

    return _ler
