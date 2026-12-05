"""
Cria o Escritor e o Leitor de demonstracao a partir do .env.

- Le ESCRITOR_* e LEITOR_* do .env (via settings).
- Idempotente: se o login ou e-mail ja existir, nao faz nada.
- Se faltar alguma variavel no .env, aquele usuario e ignorado.

Rodar (dentro da pasta backend/, com o venv ativo):
    python -m seed.criar_usuarios_demo
"""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.database.connection import SessionLocal
from app.models import PerfilUsuario, Usuario
from app.security.password_hash import gerar_hash

settings = get_settings()


def _criar_se_nao_existir(
    db: Session,
    nome: str | None,
    email: str | None,
    login: str | None,
    senha: str | None,
    perfil: PerfilUsuario,
) -> None:
    """Cria o usuario se ainda nao existir ninguem com o mesmo login ou e-mail."""
    if not all([nome, email, login, senha]):
        print(f"[seed] {perfil.value}: variaveis ausentes no .env - ignorado.")
        return

    existente = db.scalar(
        select(Usuario).where(or_(Usuario.Login == login, Usuario.Email == email))
    )
    if existente:
        print(f"[seed] {perfil.value} '{login}' ja existe - ignorado.")
        return

    db.add(
        Usuario(
            Nome=nome,
            Email=email,
            Login=login,
            SenhaHash=gerar_hash(senha),
            Perfil=perfil,
            Ativo=True,
        )
    )
    db.commit()
    print(f"[seed] {perfil.value} '{login}' criado.")


def main() -> None:
    db = SessionLocal()
    try:
        _criar_se_nao_existir(
            db,
            settings.ESCRITOR_NOME,
            settings.ESCRITOR_EMAIL,
            settings.ESCRITOR_LOGIN,
            settings.ESCRITOR_SENHA,
            PerfilUsuario.ESCRITOR,
        )
        _criar_se_nao_existir(
            db,
            settings.LEITOR_NOME,
            settings.LEITOR_EMAIL,
            settings.LEITOR_LOGIN,
            settings.LEITOR_SENHA,
            PerfilUsuario.LEITOR,
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
