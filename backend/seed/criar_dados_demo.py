"""Popula o banco com dados de demonstracao (idempotente).

Cria 3 escritores, 1 leitor e 10 livros (3 deles indisponiveis), cada livro com
3 imagens, e 3 favoritos do leitor. Tudo passa pelos services da aplicacao, entao
valem as mesmas regras da API. Pode ser executado quantas vezes quiser: o que ja
existe e preservado.

Os favoritos so sao criados junto com o leitor. Como o seed roda a cada subida da
API no Docker, isso garante que um favorito removido pelo leitor nao volte sozinho.

Executar (dentro de backend/, apos `alembic upgrade head`):
    python -m seed.criar_dados_demo
"""
import struct
import sys
import zlib
from pathlib import Path

# Permite rodar tambem como `python seed/criar_dados_demo.py`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

PASTA_IMAGENS = Path(__file__).resolve().parent / "imagens_demo"
SENHA_DEMO = "demo123"

ESCRITORES = [
    {"Nome": "Ana Souza", "Email": "ana.souza@exemplo.com", "Login": "ana.souza"},
    {"Nome": "Bruno Lima", "Email": "bruno.lima@exemplo.com", "Login": "bruno.lima"},
    {"Nome": "Carla Dias", "Email": "carla.dias@exemplo.com", "Login": "carla.dias"},
]

LEITOR = {"Nome": "Leitor Demo", "Email": "leitor@exemplo.com", "Login": "leitor.demo"}

# Livros (disponiveis, um de cada escritor) que o leitor demo ja tem nos favoritos: (login do autor, titulo).
FAVORITOS_LEITOR = [
    ("ana.souza", "O Farol de Vidro"),
    ("bruno.lima", "Receitas de Outono"),
    ("carla.dias", "Mapas de Papel"),
]

# (login do autor, titulo, descricao, disponivel). O indice na lista define a cor das imagens.
LIVROS = [
    ("ana.souza", "O Farol de Vidro",
     "Em uma vila de pescadores, um farol feito de vidro guarda um segredo que só aparece nas noites de tempestade. Uma jovem faroleira precisa decidir se revela o que viu.",
     True),
    ("ana.souza", "Cartas para o Rio",
     "Durante um ano, uma professora escreve cartas e as joga no rio da sua cidade. Quando as respostas começam a chegar, nada mais é como antes.",
     True),
    ("ana.souza", "Manual do Silêncio",
     "Ensaios curtos sobre o valor das pausas, da escuta e dos intervalos que a vida moderna insiste em preencher.",
     False),
    ("ana.souza", "A Cidade das Marés",
     "Uma cidade que some e reaparece a cada maré alta serve de cenário para três histórias que se cruzam no último dia do verão.",
     True),
    ("bruno.lima", "Receitas de Outono",
     "Quarenta receitas simples para os dias frios, acompanhadas de memórias de família e dicas para aproveitar cada ingrediente da estação.",
     True),
    ("bruno.lima", "Ventos do Sertão Azul",
     "Um vaqueiro aposentado volta ao sertão onde nasceu e encontra uma comunidade que reinventou a forma de viver com a seca.",
     True),
    ("bruno.lima", "O Último Relojoeiro",
     "Num bairro onde ninguém mais conserta relógios, um velho artesão recebe uma encomenda impossível: parar o tempo por um dia.",
     False),
    ("carla.dias", "Mapas de Papel",
     "Uma cartógrafa desenha mapas de lugares que só existem na memória das pessoas e descobre que alguns deles ainda esperam por visitantes.",
     True),
    ("carla.dias", "Noites em Ouro Velho",
     "Romance histórico ambientado em uma cidade mineira do século XVIII, entre bailes, contrabando e segredos guardados nas igrejas.",
     True),
    ("carla.dias", "Pequeno Tratado das Estações",
     "Um passeio poético pelas quatro estações do ano, com observações do cotidiano, receitas de chá e exercícios de atenção.",
     False),
]

# Uma cor por livro (mesma ordem de LIVROS).
CORES = [
    ("terracota", (176, 92, 64)),
    ("azul-petroleo", (38, 98, 120)),
    ("ocre", (196, 150, 52)),
    ("verde-musgo", (84, 112, 66)),
    ("vinho", (122, 44, 62)),
    ("areia", (190, 164, 120)),
    ("grafite", (68, 74, 84)),
    ("oliva", (110, 112, 52)),
    ("indigo", (58, 66, 130)),
    ("salmao", (214, 128, 108)),
]

LARGURA, ALTURA = 400, 600  # proporcao 2:3, a mesma das capas no front


# ---------------------------------------------------------------- imagens


def _misturar(cor: tuple[int, int, int], alvo: tuple[int, int, int], fator: float) -> tuple[int, int, int]:
    return tuple(round(c + (a - c) * fator) for c, a in zip(cor, alvo))  # type: ignore[return-value]


def _linha(cor: tuple[int, int, int], largura: int = LARGURA) -> bytes:
    return bytes(cor) * largura


def _escrever_png(caminho: Path, linhas: list[bytes]) -> None:
    """Grava um PNG RGB 8 bits a partir de linhas de pixels (sem depender de Pillow)."""

    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return (
            struct.pack(">I", len(dados))
            + tipo
            + dados
            + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF)
        )

    bruto = b"".join(b"\x00" + linha for linha in linhas)  # filtro 0 em cada linha
    cabecalho = struct.pack(">IIBBBBB", LARGURA, len(linhas), 8, 2, 0, 0, 0)
    caminho.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + bloco(b"IHDR", cabecalho)
        + bloco(b"IDAT", zlib.compress(bruto, 9))
        + bloco(b"IEND", b"")
    )


def _capa(cor: tuple[int, int, int]) -> list[bytes]:
    """Fundo liso com duas faixas escuras (lembram linhas de titulo)."""
    fundo = _linha(cor)
    faixa = _linha(_misturar(cor, (0, 0, 0), 0.35))
    linhas = []
    for y in range(ALTURA):
        em_faixa = 210 <= y < 240 or 270 <= y < 285
        linhas.append(faixa if em_faixa else fundo)
    return linhas


def _detalhe_listras(cor: tuple[int, int, int]) -> list[bytes]:
    """Fundo claro com listras verticais."""
    claro = _misturar(cor, (255, 255, 255), 0.55)
    escuro = _misturar(cor, (255, 255, 255), 0.25)
    linha = b"".join(bytes(escuro if (x // 20) % 2 else claro) for x in range(LARGURA))
    return [linha] * ALTURA


def _detalhe_moldura(cor: tuple[int, int, int]) -> list[bytes]:
    """Fundo escuro com um retangulo claro ao centro."""
    escuro = _misturar(cor, (0, 0, 0), 0.3)
    claro = _misturar(cor, (255, 255, 255), 0.5)
    fora = _linha(escuro)
    dentro = bytes(escuro) * 80 + bytes(claro) * (LARGURA - 160) + bytes(escuro) * 80
    return [dentro if 120 <= y < ALTURA - 120 else fora for y in range(ALTURA)]


def nomes_das_imagens(nome_cor: str) -> list[str]:
    return [f"{nome_cor}-1-capa.png", f"{nome_cor}-2-listras.png", f"{nome_cor}-3-moldura.png"]


def gerar_imagens_demo(pasta: Path = PASTA_IMAGENS) -> int:
    """Gera os PNGs que ainda nao existem em `pasta`. Devolve quantos foram criados."""
    pasta.mkdir(parents=True, exist_ok=True)
    criadas = 0
    for nome_cor, cor in CORES:
        arquivos = zip(
            nomes_das_imagens(nome_cor), (_capa, _detalhe_listras, _detalhe_moldura)
        )
        for nome_arquivo, montar in arquivos:
            caminho = pasta / nome_arquivo
            if not caminho.exists():
                _escrever_png(caminho, montar(cor))
                criadas += 1
    return criadas


# ---------------------------------------------------------------- seed


def criar_dados_demo() -> int:
    """Devolve 0 em sucesso (inclusive quando tudo ja existe) e 1 em erro."""
    # Imports da aplicacao aqui dentro: o gerador de imagens acima funciona sem o resto.
    from sqlalchemy.exc import OperationalError, ProgrammingError

    from app.database.connection import SessionLocal
    from app.errors.excecoes import ErroDeNegocio, NaoEncontrado
    from app.models.perfil_usuario import PerfilUsuario
    from app.repositories.livro_repository import LivroRepository
    from app.repositories.usuario_repository import UsuarioRepository
    from app.schemas.auth_schemas import CadastroLeitorRequest
    from app.schemas.usuario_schemas import EscritorCreateRequest
    from app.services.auth_service import AuthService
    from app.services.escritor_service import EscritorService
    from app.services.favorito_service import FavoritoService
    from app.services.livro_service import DadosLivro, LivroService
    from app.storage.validar_imagem import ArquivoEnviado

    novas = gerar_imagens_demo()
    if novas:
        print(f"Imagens de demonstracao geradas em {PASTA_IMAGENS} ({novas} arquivos).")

    resumo = {"escritores": [0, 0], "leitor": [0, 0], "livros": [0, 0]}  # [criados, ja existiam]
    favoritos_criados = 0

    try:
        with SessionLocal() as db:
            usuarios = UsuarioRepository(db)
            livros_repo = LivroRepository(db)
            livro_service = LivroService(db)

            # --- escritores ---
            autores = {}
            for dados in ESCRITORES:
                existente = usuarios.buscar_por_login(dados["Login"])
                if existente is None:
                    autores[dados["Login"]] = EscritorService(db).cadastrar(
                        EscritorCreateRequest(**dados, Senha=SENHA_DEMO)
                    )
                    resumo["escritores"][0] += 1
                elif existente.Perfil == PerfilUsuario.ESCRITOR:
                    autores[dados["Login"]] = existente
                    resumo["escritores"][1] += 1
                else:
                    print(f"O login '{dados['Login']}' ja existe com outro perfil. Abortando.")
                    return 1

            # --- leitor ---
            leitor_novo = None
            if usuarios.buscar_por_login(LEITOR["Login"]) is None:
                leitor_novo = AuthService(db).cadastrar_leitor(CadastroLeitorRequest(**LEITOR, Senha=SENHA_DEMO))
                resumo["leitor"][0] += 1
            else:
                resumo["leitor"][1] += 1

            # --- livros ---
            titulos_existentes: dict[str, set[str]] = {}
            for indice, (login, titulo, descricao, disponivel) in enumerate(LIVROS):
                autor = autores[login]
                if login not in titulos_existentes:
                    atuais = livros_repo.listar_do_autor(autor.IDUsuario, limit=1000, offset=0)
                    titulos_existentes[login] = {livro.Nome for livro in atuais}
                if titulo in titulos_existentes[login]:
                    resumo["livros"][1] += 1
                    continue

                nome_cor = CORES[indice][0]
                arquivos = [
                    ArquivoEnviado(nome=nome, conteudo=(PASTA_IMAGENS / nome).read_bytes())
                    for nome in nomes_das_imagens(nome_cor)
                ]
                livro_service.criar(
                    autor,
                    DadosLivro(
                        nome=titulo, descricao=descricao, disponivel=disponivel, arquivos=arquivos
                    ),
                )
                resumo["livros"][0] += 1

            # --- favoritos (so para o leitor criado agora; veja a docstring do modulo) ---
            if leitor_novo is not None:
                favorito_service = FavoritoService(db)
                for login, titulo in FAVORITOS_LEITOR:
                    livros_do_autor = livros_repo.listar_do_autor(autores[login].IDUsuario, limit=1000, offset=0)
                    livro = next((item for item in livros_do_autor if item.Nome == titulo), None)
                    try:
                        if livro is None:
                            raise NaoEncontrado("Livro não encontrado.")
                        favorito_service.favoritar(leitor_novo, livro.IDLivro)
                    except NaoEncontrado:
                        # Livro ausente ou oculto: o favorito de exemplo nao deve impedir a API de subir.
                        print(f"Favorito de exemplo ignorado: '{titulo}' nao esta disponivel.")
                        continue
                    favoritos_criados += 1
    except (OperationalError, ProgrammingError):
        print("Nao foi possivel acessar as tabelas. Rode antes: alembic upgrade head")
        return 1
    except ErroDeNegocio as erro:
        print(f"Nao foi possivel criar os dados de demonstracao: {erro.mensagem}")
        return 1

    for rotulo, (criados, existentes) in resumo.items():
        print(f"{rotulo.capitalize()}: {criados} criados, {existentes} ja existiam.")
    if resumo["leitor"][0]:
        print(f"Favoritos: {favoritos_criados} criados para o leitor.")
    else:
        print("Favoritos: leitor ja existia, os favoritos dele foram preservados.")
    print(f"\nLogins de demonstracao (senha de todos: {SENHA_DEMO})")
    for dados in ESCRITORES:
        print(f"  escritor: {dados['Login']}")
    print(f"  leitor:   {LEITOR['Login']}")
    return 0


if __name__ == "__main__":
    sys.exit(criar_dados_demo())
