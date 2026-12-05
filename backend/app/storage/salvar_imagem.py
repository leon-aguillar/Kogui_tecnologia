"""Gravacao e remocao de imagens em disco (backend/uploads/), com nome UUID."""
import uuid
from pathlib import Path

from app.config.settings import get_settings

PREFIXO_CAMINHO = "uploads"  # o Caminho gravado no banco e "uploads/<uuid>.<ext>"


def salvar_imagem(conteudo: bytes, extensao: str) -> str:
    """Grava o arquivo com nome UUID e devolve o Caminho (ex.: 'uploads/3f2a....jpg')."""
    pasta = get_settings().upload_path
    pasta.mkdir(parents=True, exist_ok=True)
    nome = f"{uuid.uuid4().hex}.{extensao}"
    (pasta / nome).write_bytes(conteudo)
    return f"{PREFIXO_CAMINHO}/{nome}"


def apagar_imagem(caminho: str) -> None:
    """Apaga o arquivo do Caminho informado. Ignora arquivo inexistente ou erro de disco.

    Usa so o nome do arquivo, evitando sair da pasta de uploads."""
    nome = Path(caminho).name
    if not nome:
        return
    try:
        (get_settings().upload_path / nome).unlink(missing_ok=True)
    except OSError:
        pass
