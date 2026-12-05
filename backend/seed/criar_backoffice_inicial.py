"""Cria o usuario BackOffice inicial a partir de ADMIN_* do .env (idempotente).

Executar (dentro de backend/, apos `alembic upgrade head`):
    python -m seed.criar_backoffice_inicial
"""
import sys
from pathlib import Path

# Permite rodar tambem como `python seed/criar_backoffice_inicial.py`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import ValidationError  # noqa: E402
from sqlalchemy.exc import OperationalError, ProgrammingError  # noqa: E402

from app.config.settings import get_settings  # noqa: E402
from app.database.connection import SessionLocal  # noqa: E402
from app.models.perfil_usuario import PerfilUsuario  # noqa: E402
from app.repositories.usuario_repository import UsuarioRepository  # noqa: E402
from app.schemas.usuario_schemas import NovoUsuarioBase  # noqa: E402
from app.security.password_hash import gerar_hash  # noqa: E402


def criar_backoffice_inicial() -> int:
    """Devolve 0 em sucesso (inclusive quando ja existe) e 1 em erro de configuracao."""
    settings = get_settings()
    campos = {
        "ADMIN_NOME": settings.ADMIN_NOME,
        "ADMIN_EMAIL": settings.ADMIN_EMAIL,
        "ADMIN_LOGIN": settings.ADMIN_LOGIN,
        "ADMIN_SENHA": settings.ADMIN_SENHA,
    }
    faltando = [nome for nome, valor in campos.items() if not valor]
    if faltando:
        print(f"Defina no .env: {', '.join(faltando)}")
        return 1

    # Reaproveita as validacoes e normalizacoes (minusculas, espacos) dos schemas.
    try:
        dados = NovoUsuarioBase(
            Nome=settings.ADMIN_NOME,
            Email=settings.ADMIN_EMAIL,
            Login=settings.ADMIN_LOGIN,
            Senha=settings.ADMIN_SENHA,
        )
    except ValidationError as erro:
        print("Valores ADMIN_* invalidos no .env:")
        for item in erro.errors():
            print(f"  - {item['loc'][0]}: {item['msg']}")
        return 1

    try:
        with SessionLocal() as db:
            usuarios = UsuarioRepository(db)
            existente = usuarios.buscar_por_login(dados.Login) or usuarios.buscar_por_email(dados.Email)
            if existente is not None:
                print(f"BackOffice ja existe (login '{existente.Login}'). Nada a fazer.")
                return 0

            usuario = usuarios.criar(
                nome=dados.Nome,
                email=dados.Email,
                login=dados.Login,
                senha_hash=gerar_hash(dados.Senha),
                perfil=PerfilUsuario.BACKOFFICE,
            )
            print(f"BackOffice criado: login '{usuario.Login}' (ID {usuario.IDUsuario}).")
            return 0
    except (OperationalError, ProgrammingError):
        print("Nao foi possivel acessar as tabelas. Rode antes: alembic upgrade head")
        return 1


if __name__ == "__main__":
    sys.exit(criar_backoffice_inicial())
