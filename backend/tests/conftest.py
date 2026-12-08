"""Configuracao dos testes: escolha do banco, uploads temporarios e fixtures
de usuario/token por perfil.

O banco e escolhido na linha de comando:
    pytest                  -> SQLite temporario (padrao, nao precisa instalar nada)
    pytest --db postgres    -> PostgreSQL, no banco "<POSTGRES_DB>_test" (criado se faltar)

IMPORTANTE: a aplicacao so e importada DEPOIS que pytest_configure define o
DATABASE_URL, por isso os imports de `app` ficam dentro das fixtures. Os testes
nunca tocam em backend/kogui.db, no banco "kogui" do Docker nem em backend/uploads/.
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from dotenv import dotenv_values

if TYPE_CHECKING:
    from app.models.perfil_usuario import PerfilUsuario

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

_PASTA_TESTES = Path(tempfile.mkdtemp(prefix="kogui_testes_"))
os.environ["UPLOAD_DIR"] = str(_PASTA_TESTES / "uploads")
os.environ["JWT_SECRET"] = "segredo-somente-para-testes"
os.environ["JWT_EXPIRE_MINUTES"] = "60"
os.environ["CORS_ORIGINS"] = "http://localhost:4200"

# Cada teste apaga e recria as tabelas: so aceitamos bancos com nome terminado em "_test".
_NOME_BANCO_TESTE = re.compile(r"^[A-Za-z0-9_]+_test$")

SENHA = "senha-de-teste"


# ----------------------------------------------------------------- escolha do banco


def pytest_addoption(parser):
    parser.addoption(
        "--db",
        choices=("sqlite", "postgres"),
        default="sqlite",
        help="Banco usado nos testes: sqlite (padrao, arquivo temporario) ou postgres.",
    )


def pytest_configure(config):
    if config.getoption("--db") == "postgres":
        url = _url_postgres()
        _garantir_banco_postgres(url)
    else:
        url = f"sqlite:///{(_PASTA_TESTES / 'teste.db').as_posix()}"
    os.environ["DATABASE_URL"] = url


def pytest_report_header(config):
    return f"banco dos testes: {config.getoption('--db')}"


def _url_postgres() -> str:
    """TEST_POSTGRES_URL (usada no Docker) ou, no modo local, os dados do .env da raiz
    apontando para localhost, com o sufixo "_test" no nome do banco."""
    if url := os.environ.get("TEST_POSTGRES_URL"):
        return url
    env = {**dotenv_values(BACKEND.parent / ".env.example"), **dotenv_values(BACKEND.parent / ".env")}
    usuario = env.get("POSTGRES_USER") or "kogui"
    senha = env.get("POSTGRES_PASSWORD") or ""
    banco = env.get("POSTGRES_DB") or "kogui"
    porta = env.get("DB_PORT") or "5432"
    return f"postgresql+psycopg://{usuario}:{senha}@localhost:{porta}/{banco}_test"


def _garantir_banco_postgres(url: str) -> None:
    """Valida o nome do banco de testes e o cria se ainda nao existir."""
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url
    from sqlalchemy.exc import OperationalError

    alvo = make_url(url)
    if not _NOME_BANCO_TESTE.match(alvo.database or ""):
        pytest.exit(f"O banco dos testes deve terminar em '_test' (recebido: {alvo.database!r}).", returncode=4)

    try:
        admin = create_engine(alvo.set(database="postgres"), isolation_level="AUTOCOMMIT")
    except ModuleNotFoundError:
        pytest.exit(
            'Driver do PostgreSQL ausente. Instale com: pip install "psycopg[binary]" '
            "(ou rode os testes pelo Docker: docker compose run --rm tests).",
            returncode=4,
        )
    try:
        with admin.connect() as conexao:
            existe = conexao.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :nome"), {"nome": alvo.database}
            )
            if not existe:
                conexao.execute(text(f'CREATE DATABASE "{alvo.database}"'))
    except OperationalError as erro:
        pytest.exit(
            f"Nao foi possivel conectar ao PostgreSQL em {alvo.host}:{alvo.port}. "
            f"Suba o banco com: docker compose up -d db\n{erro.orig}",
            returncode=4,
        )
    finally:
        admin.dispose()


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
def _trava_e_limpeza_final():
    from app.database.connection import engine

    # Trava de seguranca: o banco TEM de ser o temporario (SQLite) ou um "*_test" (PostgreSQL).
    if engine.dialect.name == "sqlite":
        assert "kogui_testes_" in (engine.url.database or ""), "Os testes devem usar o banco temporario."
    else:
        assert _NOME_BANCO_TESTE.match(engine.url.database or ""), "Os testes devem usar um banco *_test."
    yield
    engine.dispose()
    shutil.rmtree(_PASTA_TESTES, ignore_errors=True)


@pytest.fixture(autouse=True)
def banco_limpo():
    """Antes de cada teste: tabelas vazias e pasta de uploads vazia."""
    import app.models  # noqa: F401  (registra as tabelas em Base.metadata)
    from app.config.settings import get_settings
    from app.database.base import Base
    from app.database.connection import engine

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
    from fastapi.testclient import TestClient

    from app.main import app as aplicacao

    with TestClient(aplicacao) as cliente:
        yield cliente


@pytest.fixture
def pasta_uploads() -> Path:
    from app.config.settings import get_settings

    return get_settings().upload_path


@pytest.fixture(scope="session")
def hash_da_senha() -> str:
    """O bcrypt e lento de proposito; calculamos uma vez e reaproveitamos nos usuarios."""
    from app.security.password_hash import gerar_hash

    return gerar_hash(SENHA)


# ----------------------------------------------------------------- usuarios e tokens


@pytest.fixture
def criar_usuario(hash_da_senha):
    from app.access_token.jwt_token import criar_token
    from app.database.connection import SessionLocal
    from app.repositories.usuario_repository import UsuarioRepository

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
    from app.models.perfil_usuario import PerfilUsuario

    return criar_usuario(PerfilUsuario.BACKOFFICE, login="backoffice")


@pytest.fixture
def escritor(criar_usuario) -> UsuarioTeste:
    from app.models.perfil_usuario import PerfilUsuario

    return criar_usuario(PerfilUsuario.ESCRITOR, login="escritor", nome="Escritor Principal")


@pytest.fixture
def outro_escritor(criar_usuario) -> UsuarioTeste:
    from app.models.perfil_usuario import PerfilUsuario

    return criar_usuario(PerfilUsuario.ESCRITOR, login="escritor2", nome="Outro Escritor")


@pytest.fixture
def leitor(criar_usuario) -> UsuarioTeste:
    from app.models.perfil_usuario import PerfilUsuario

    return criar_usuario(PerfilUsuario.LEITOR, login="leitor", nome="Leitor Principal")


@pytest.fixture
def outro_leitor(criar_usuario) -> UsuarioTeste:
    from app.models.perfil_usuario import PerfilUsuario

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
