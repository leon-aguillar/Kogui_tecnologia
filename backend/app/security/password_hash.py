"""Hash seguro de senhas com bcrypt (funcoes puras, sem acesso ao banco).

Usa a lib `bcrypt` diretamente; se ela nao estiver instalada, usa `passlib[bcrypt]`.
"""
try:
    import bcrypt as _bcrypt

    _USA_PASSLIB = False
except ImportError:  # pragma: no cover - depende do requirements.txt
    from passlib.context import CryptContext

    _contexto = CryptContext(schemes=["bcrypt"], deprecated="auto")
    _USA_PASSLIB = True

# O bcrypt so considera os primeiros 72 bytes da senha.
_LIMITE_BYTES = 72


def _para_bytes(senha: str) -> bytes:
    return senha.encode("utf-8")[:_LIMITE_BYTES]


def gerar_hash(senha: str) -> str:
    """Devolve o hash bcrypt (com salt) da senha."""
    if _USA_PASSLIB:  # pragma: no cover
        return _contexto.hash(senha)
    return _bcrypt.hashpw(_para_bytes(senha), _bcrypt.gensalt()).decode("utf-8")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    """True se a senha corresponde ao hash. Hash malformado resulta em False."""
    try:
        if _USA_PASSLIB:  # pragma: no cover
            return _contexto.verify(senha, senha_hash)
        return _bcrypt.checkpw(_para_bytes(senha), senha_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False
