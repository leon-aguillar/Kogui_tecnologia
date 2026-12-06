"""Livros: publicacao, edicao, visibilidade, catalogo publico, detalhe e listagens do painel."""
import json
from pathlib import Path

import pytest

from app.models.perfil_usuario import PerfilUsuario

TAMANHO_MAXIMO = 5 * 1024 * 1024


def formulario(nome="Livro de teste", descricao="Descrição do livro", **extras) -> dict:
    dados = {"Nome": nome, "Descricao": descricao}
    dados.update(extras)
    return dados


def arquivos_no_disco(pasta: Path) -> list[Path]:
    return [a for a in pasta.iterdir() if a.is_file()]


# =================================================================== criar livro


def test_escritor_cria_livro_com_tres_imagens(client, escritor, enviar_imagens, pasta_uploads, ler_arquivo, png):
    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario("O Farol"), files=enviar_imagens(3)
    )

    assert resposta.status_code == 201, resposta.text
    livro = resposta.json()
    assert livro["Nome"] == "O Farol"
    assert livro["Disponivel"] is True  # padrao do POST
    assert livro["IDUsuario"] == escritor.id
    assert livro["AutorNome"] == escritor.nome
    assert [i["Ordem"] for i in livro["Imagens"]] == [1, 2, 3]
    assert livro["CriadoEm"].endswith("Z") or "+00:00" in livro["CriadoEm"]
    for indice, imagem in enumerate(livro["Imagens"]):
        assert imagem["Caminho"].startswith("uploads/")
        assert ler_arquivo(imagem["Caminho"]) == png(indice)
    assert len(arquivos_no_disco(pasta_uploads)) == 3


def test_imagem_enviada_e_servida_em_uploads(client, escritor, novo_livro, png):
    livro = novo_livro(escritor)

    resposta = client.get("/" + livro["Imagens"][0]["Caminho"])

    assert resposta.status_code == 200
    assert resposta.content == png(0)


def test_livro_pode_ser_criado_como_indisponivel(client, escritor, novo_livro):
    livro = novo_livro(escritor, disponivel=False)

    assert livro["Disponivel"] is False


@pytest.mark.parametrize("quantidade", [0, 1, 2])
def test_menos_de_tres_imagens_retorna_422_e_nao_grava_nada(
    client, escritor, enviar_imagens, pasta_uploads, quantidade
):
    arquivos = enviar_imagens(quantidade) or None
    resposta = client.post("/livros", headers=escritor.headers, data=formulario(), files=arquivos)

    assert resposta.status_code == 422
    assert arquivos_no_disco(pasta_uploads) == []
    assert client.get("/meus-livros", headers=escritor.headers).json()["total"] == 0


@pytest.mark.parametrize(
    "dados",
    [{"Descricao": "sem nome"}, {"Nome": "sem descricao"}, {"Nome": "   ", "Descricao": "x"}, {"Nome": "x", "Descricao": "   "}],
)
def test_nome_e_descricao_sao_obrigatorios(client, escritor, enviar_imagens, dados):
    resposta = client.post("/livros", headers=escritor.headers, data=dados, files=enviar_imagens(3))

    assert resposta.status_code == 422


def test_arquivo_de_tipo_nao_suportado_retorna_422(client, escritor, enviar_imagens, pasta_uploads):
    gif = ("Imagens", ("capa.gif", b"GIF89a" + b"0" * 20, "image/gif"))

    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario(), files=enviar_imagens(2) + [gif]
    )

    assert resposta.status_code == 422
    assert arquivos_no_disco(pasta_uploads) == []


def test_arquivo_que_so_finge_ser_imagem_retorna_422(client, escritor, enviar_imagens):
    falso = ("Imagens", ("foto.png", b"isto nao e uma imagem", "image/png"))

    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario(), files=enviar_imagens(2) + [falso]
    )

    assert resposta.status_code == 422


def test_arquivo_acima_de_5mb_retorna_422(client, escritor, enviar_imagens, pasta_uploads):
    grande = ("Imagens", ("grande.png", b"\x89PNG\r\n\x1a\n" + b"0" * TAMANHO_MAXIMO, "image/png"))

    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario(), files=enviar_imagens(2) + [grande]
    )

    assert resposta.status_code == 422
    assert arquivos_no_disco(pasta_uploads) == []


@pytest.mark.parametrize("formato", ["png", "jpg", "webp"])
def test_aceita_png_jpg_e_webp(client, escritor, enviar_imagens, formato):
    assinaturas = {
        "png": b"\x89PNG\r\n\x1a\n",
        "jpg": b"\xff\xd8\xff\xe0",
        "webp": b"RIFF\x00\x00\x00\x00WEBP",
    }
    tres = [("Imagens", (f"i{n}.{formato}", assinaturas[formato] + bytes([n]) * 10, "application/octet-stream")) for n in range(3)]

    resposta = client.post("/livros", headers=escritor.headers, data=formulario(), files=tres)

    assert resposta.status_code == 201
    assert all(i["Caminho"].endswith("." + formato) for i in resposta.json()["Imagens"])


def test_sem_token_nao_cria_livro(client, enviar_imagens):
    resposta = client.post("/livros", data=formulario(), files=enviar_imagens(3))

    assert resposta.status_code == 401


@pytest.mark.parametrize("quem", ["leitor", "backoffice"])
def test_somente_escritor_cria_livro(client, request, enviar_imagens, quem):
    usuario = request.getfixturevalue(quem)

    resposta = client.post("/livros", headers=usuario.headers, data=formulario(), files=enviar_imagens(3))

    assert resposta.status_code == 403


# =================================================================== campo Ordem no POST


def test_ordem_no_post_define_a_sequencia_das_imagens(client, escritor, enviar_imagens, ler_arquivo, png):
    ordem = json.dumps(["nova:2", "nova:0", "nova:1"])

    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario(Ordem=ordem), files=enviar_imagens(3)
    )

    assert resposta.status_code == 201
    imagens = resposta.json()["Imagens"]
    assert [i["Ordem"] for i in imagens] == [1, 2, 3]
    assert [ler_arquivo(i["Caminho"]) for i in imagens] == [png(2), png(0), png(1)]


@pytest.mark.parametrize(
    "ordem",
    [
        "isto nao e json",
        '{"a": 1}',
        "[1, 2, 3]",
        '["nova:9", "nova:0", "nova:1"]',  # indice sem arquivo
        '["nova:0", "nova:0", "nova:1"]',  # repetido
        '["nova:0", "nova:1"]',  # arquivo nao referenciado
        '["foo:1", "nova:0", "nova:1"]',  # tipo desconhecido
        '["existente:1", "nova:0", "nova:1", "nova:2"]',  # livro novo nao tem imagem existente
    ],
)
def test_ordem_mal_formada_retorna_400_e_nao_grava_nada(
    client, escritor, enviar_imagens, pasta_uploads, ordem
):
    resposta = client.post(
        "/livros", headers=escritor.headers, data=formulario(Ordem=ordem), files=enviar_imagens(3)
    )

    assert resposta.status_code == 400
    assert arquivos_no_disco(pasta_uploads) == []


# =================================================================== editar livro


def test_dono_edita_livro_sem_mexer_nas_imagens(client, escritor, novo_livro):
    livro = novo_livro(escritor, "Titulo antigo")

    resposta = client.put(
        f"/livros/{livro['IDLivro']}",
        headers=escritor.headers,
        data=formulario("Titulo novo", "Descricao nova"),
    )

    assert resposta.status_code == 200, resposta.text
    editado = resposta.json()
    assert editado["Nome"] == "Titulo novo"
    assert editado["Descricao"] == "Descricao nova"
    assert [i["IDImagemLivro"] for i in editado["Imagens"]] == [i["IDImagemLivro"] for i in livro["Imagens"]]
    assert editado["AtualizadoEm"] >= livro["AtualizadoEm"]


def test_backoffice_edita_livro_de_qualquer_escritor(client, escritor, backoffice, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.put(
        f"/livros/{livro['IDLivro']}", headers=backoffice.headers, data=formulario("Editado pelo admin")
    )

    assert resposta.status_code == 200
    assert resposta.json()["Nome"] == "Editado pelo admin"
    assert resposta.json()["IDUsuario"] == escritor.id  # o autor continua sendo o escritor


def test_escritor_nao_edita_livro_de_outro_escritor(client, escritor, outro_escritor, novo_livro):
    livro = novo_livro(escritor, "Original")

    resposta = client.put(
        f"/livros/{livro['IDLivro']}", headers=outro_escritor.headers, data=formulario("Invadido")
    )

    assert resposta.status_code == 403
    assert client.get(f"/livros/{livro['IDLivro']}").json()["Nome"] == "Original"


def test_leitor_nao_edita_livro(client, escritor, leitor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.put(f"/livros/{livro['IDLivro']}", headers=leitor.headers, data=formulario())

    assert resposta.status_code == 403


def test_editar_sem_token_retorna_401(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    assert client.put(f"/livros/{livro['IDLivro']}", data=formulario()).status_code == 401


def test_editar_livro_inexistente_retorna_404(client, escritor):
    assert client.put("/livros/99999", headers=escritor.headers, data=formulario()).status_code == 404


def test_editar_com_campos_invalidos_retorna_422(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.put(f"/livros/{livro['IDLivro']}", headers=escritor.headers, data={"Nome": "so nome"})

    assert resposta.status_code == 422


def test_editar_trocando_uma_imagem(client, escritor, novo_livro, enviar_imagens, pasta_uploads, ler_arquivo, png):
    livro = novo_livro(escritor)
    a, b, c = livro["Imagens"]
    ordem = json.dumps([f"existente:{a['IDImagemLivro']}", "nova:0", f"existente:{c['IDImagemLivro']}"])

    resposta = client.put(
        f"/livros/{livro['IDLivro']}",
        headers=escritor.headers,
        data=formulario(Ordem=ordem),
        files=enviar_imagens(1, inicio=10),
    )

    assert resposta.status_code == 200, resposta.text
    imagens = resposta.json()["Imagens"]
    assert [i["Ordem"] for i in imagens] == [1, 2, 3]
    assert imagens[0]["IDImagemLivro"] == a["IDImagemLivro"]
    assert imagens[2]["IDImagemLivro"] == c["IDImagemLivro"]
    assert b["IDImagemLivro"] not in [i["IDImagemLivro"] for i in imagens]
    assert ler_arquivo(imagens[1]["Caminho"]) == png(10)
    # a imagem retirada saiu do disco; as demais continuam la
    nomes_no_disco = {p.name for p in arquivos_no_disco(pasta_uploads)}
    assert Path(b["Caminho"]).name not in nomes_no_disco
    assert nomes_no_disco == {Path(i["Caminho"]).name for i in imagens}


def test_editar_reordenando_as_imagens_existentes(client, escritor, novo_livro):
    livro = novo_livro(escritor)
    ids = [i["IDImagemLivro"] for i in livro["Imagens"]]
    ordem = json.dumps([f"existente:{ids[2]}", f"existente:{ids[0]}", f"existente:{ids[1]}"])

    resposta = client.put(
        f"/livros/{livro['IDLivro']}", headers=escritor.headers, data=formulario(Ordem=ordem)
    )

    assert resposta.status_code == 200
    novas = resposta.json()["Imagens"]
    assert [i["IDImagemLivro"] for i in novas] == [ids[2], ids[0], ids[1]]
    assert [i["Ordem"] for i in novas] == [1, 2, 3]


def test_editar_deixando_menos_de_tres_imagens_retorna_422_e_nada_muda(
    client, escritor, novo_livro, pasta_uploads
):
    livro = novo_livro(escritor)
    a, b, _ = livro["Imagens"]
    ordem = json.dumps([f"existente:{a['IDImagemLivro']}", f"existente:{b['IDImagemLivro']}"])

    resposta = client.put(
        f"/livros/{livro['IDLivro']}", headers=escritor.headers, data=formulario("Nao deve mudar", Ordem=ordem)
    )

    assert resposta.status_code == 422
    atual = client.get(f"/livros/{livro['IDLivro']}").json()
    assert atual["Nome"] == livro["Nome"]
    assert len(atual["Imagens"]) == 3
    assert len(arquivos_no_disco(pasta_uploads)) == 3


def test_editar_com_arquivo_invalido_retorna_422_e_nada_muda(client, escritor, novo_livro, pasta_uploads):
    livro = novo_livro(escritor)
    ordem = json.dumps([f"existente:{i['IDImagemLivro']}" for i in livro["Imagens"]] + ["nova:0"])
    ruim = [("Imagens", ("x.png", b"nao e imagem", "image/png"))]

    resposta = client.put(
        f"/livros/{livro['IDLivro']}", headers=escritor.headers, data=formulario(Ordem=ordem), files=ruim
    )

    assert resposta.status_code == 422
    assert len(arquivos_no_disco(pasta_uploads)) == 3
    assert len(client.get(f"/livros/{livro['IDLivro']}").json()["Imagens"]) == 3


def test_editar_sem_ordem_mantem_as_existentes_e_acrescenta_as_novas(
    client, escritor, novo_livro, enviar_imagens
):
    livro = novo_livro(escritor)

    resposta = client.put(
        f"/livros/{livro['IDLivro']}",
        headers=escritor.headers,
        data=formulario(),
        files=enviar_imagens(1, inicio=20),
    )

    assert resposta.status_code == 200
    imagens = resposta.json()["Imagens"]
    assert len(imagens) == 4
    assert [i["IDImagemLivro"] for i in imagens[:3]] == [i["IDImagemLivro"] for i in livro["Imagens"]]
    assert [i["Ordem"] for i in imagens] == [1, 2, 3, 4]


def test_ordem_com_imagem_de_outro_livro_retorna_400(client, escritor, novo_livro):
    livro1 = novo_livro(escritor, "Livro 1")
    livro2 = novo_livro(escritor, "Livro 2")
    ids1 = [i["IDImagemLivro"] for i in livro1["Imagens"]]
    intruso = livro2["Imagens"][0]["IDImagemLivro"]
    ordem = json.dumps([f"existente:{ids1[0]}", f"existente:{ids1[1]}", f"existente:{intruso}"])

    resposta = client.put(
        f"/livros/{livro1['IDLivro']}", headers=escritor.headers, data=formulario(Ordem=ordem)
    )

    assert resposta.status_code == 400


def test_editar_sem_disponivel_mantem_o_valor_atual(client, escritor, novo_livro):
    livro = novo_livro(escritor, disponivel=False)

    sem_campo = client.put(f"/livros/{livro['IDLivro']}", headers=escritor.headers, data=formulario())
    assert sem_campo.json()["Disponivel"] is False

    com_campo = client.put(
        f"/livros/{livro['IDLivro']}", headers=escritor.headers, data=formulario(Disponivel="true")
    )
    assert com_campo.json()["Disponivel"] is True


# =================================================================== visibilidade


def test_dono_altera_a_visibilidade(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.patch(
        f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": False}
    )

    assert resposta.status_code == 200
    assert resposta.json()["Disponivel"] is False


def test_backoffice_altera_a_visibilidade_de_qualquer_livro(client, escritor, backoffice, novo_livro):
    livro = novo_livro(escritor, disponivel=False)

    resposta = client.patch(
        f"/livros/{livro['IDLivro']}/visibilidade", headers=backoffice.headers, json={"Disponivel": True}
    )

    assert resposta.status_code == 200
    assert resposta.json()["Disponivel"] is True


@pytest.mark.parametrize("quem,status", [("outro_escritor", 403), ("leitor", 403)])
def test_visibilidade_de_livro_alheio_ou_por_leitor_retorna_403(client, escritor, novo_livro, request, quem, status):
    livro = novo_livro(escritor)
    usuario = request.getfixturevalue(quem)

    resposta = client.patch(
        f"/livros/{livro['IDLivro']}/visibilidade", headers=usuario.headers, json={"Disponivel": False}
    )

    assert resposta.status_code == status
    assert client.get(f"/livros/{livro['IDLivro']}").status_code == 200  # continua visivel


def test_visibilidade_sem_token_retorna_401(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.patch(f"/livros/{livro['IDLivro']}/visibilidade", json={"Disponivel": False})

    assert resposta.status_code == 401


def test_visibilidade_de_livro_inexistente_retorna_404(client, escritor):
    resposta = client.patch("/livros/99999/visibilidade", headers=escritor.headers, json={"Disponivel": False})

    assert resposta.status_code == 404


def test_visibilidade_com_corpo_invalido_retorna_422(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.patch(
        f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": "talvez"}
    )

    assert resposta.status_code == 422


# =================================================================== catalogo publico


def test_catalogo_publico_so_mostra_disponiveis_sem_precisar_de_login(client, escritor, novo_livro):
    visivel = novo_livro(escritor, "Visivel")
    novo_livro(escritor, "Oculto", disponivel=False)

    resposta = client.get("/livros")

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["total"] == 1
    assert [l["IDLivro"] for l in corpo["items"]] == [visivel["IDLivro"]]
    assert corpo["page"] == 1 and corpo["page_size"] == 12


def test_catalogo_nao_mostra_ocultos_nem_para_o_dono(client, escritor, novo_livro):
    novo_livro(escritor, "Oculto", disponivel=False)

    resposta = client.get("/livros", headers=escritor.headers)

    assert resposta.json()["total"] == 0


def test_livro_ocultado_some_do_catalogo(client, escritor, novo_livro):
    livro = novo_livro(escritor)
    assert client.get("/livros").json()["total"] == 1

    client.patch(f"/livros/{livro['IDLivro']}/visibilidade", headers=escritor.headers, json={"Disponivel": False})

    assert client.get("/livros").json()["total"] == 0


def test_catalogo_ordena_do_mais_recente_ao_mais_antigo(client, escritor, novo_livro):
    for nome in ("A", "B", "C"):
        novo_livro(escritor, nome)

    nomes = [l["Nome"] for l in client.get("/livros").json()["items"]]

    assert nomes == ["C", "B", "A"]


def test_catalogo_pagina_os_resultados(client, escritor, novo_livro):
    for numero in range(5):
        novo_livro(escritor, f"Livro {numero}")

    p1 = client.get("/livros?page=1&page_size=2").json()
    p2 = client.get("/livros?page=2&page_size=2").json()
    p3 = client.get("/livros?page=3&page_size=2").json()
    p4 = client.get("/livros?page=4&page_size=2").json()

    assert [len(p["items"]) for p in (p1, p2, p3, p4)] == [2, 2, 1, 0]
    assert p1["total"] == p4["total"] == 5
    ids = [l["IDLivro"] for p in (p1, p2, p3) for l in p["items"]]
    assert len(set(ids)) == 5


@pytest.mark.parametrize("consulta", ["page=0", "page_size=0", "page_size=51"])
def test_catalogo_com_paginacao_invalida_retorna_422(client, consulta):
    assert client.get(f"/livros?{consulta}").status_code == 422


def test_filtro_por_nome_nao_diferencia_maiusculas_e_ignora_espacos_nas_pontas(client, escritor, novo_livro):
    novo_livro(escritor, "O Farol de Vidro")
    novo_livro(escritor, "Receitas de Outono")

    for termo in ("farol", "FAROL", "  FaRoL  "):
        corpo = client.get("/livros", params={"nome": termo}).json()
        assert [l["Nome"] for l in corpo["items"]] == ["O Farol de Vidro"], termo


def test_filtro_por_autor_busca_no_nome_do_escritor(client, criar_usuario, novo_livro):
    machado = criar_usuario(PerfilUsuario.ESCRITOR, login="machado", nome="Machado de Teste")
    clarice = criar_usuario(PerfilUsuario.ESCRITOR, login="clarice", nome="Clarice de Teste")
    novo_livro(machado, "Livro do Machado")
    novo_livro(clarice, "Livro da Clarice")

    corpo = client.get("/livros", params={"autor": "machado"}).json()

    assert [l["AutorNome"] for l in corpo["items"]] == ["Machado de Teste"]
    assert corpo["total"] == 1


def test_busca_geral_procura_no_titulo_ou_no_autor(client, criar_usuario, novo_livro):
    joaquim = criar_usuario(PerfilUsuario.ESCRITOR, login="joaquim", nome="Joaquim Autor")
    maria = criar_usuario(PerfilUsuario.ESCRITOR, login="maria", nome="Maria Escritora")
    novo_livro(joaquim, "Memorias de Verao")
    novo_livro(maria, "Joaquim e o Mar")  # "joaquim" aparece no titulo

    por_autor_ou_titulo = client.get("/livros", params={"busca": "joaquim"}).json()
    so_titulo = client.get("/livros", params={"busca": "verao"}).json()
    so_autor = client.get("/livros", params={"busca": "escritora"}).json()

    assert por_autor_ou_titulo["total"] == 2
    assert [l["Nome"] for l in so_titulo["items"]] == ["Memorias de Verao"]
    assert [l["Nome"] for l in so_autor["items"]] == ["Joaquim e o Mar"]


def test_filtros_de_nome_e_autor_se_combinam(client, criar_usuario, novo_livro):
    ana = criar_usuario(PerfilUsuario.ESCRITOR, login="ana", nome="Ana Autora")
    bia = criar_usuario(PerfilUsuario.ESCRITOR, login="bia", nome="Bia Autora")
    novo_livro(ana, "Mar Azul")
    novo_livro(ana, "Serra Verde")
    novo_livro(bia, "Mar Vermelho")

    corpo = client.get("/livros", params={"nome": "mar", "autor": "ana"}).json()

    assert [l["Nome"] for l in corpo["items"]] == ["Mar Azul"]


def test_filtro_sem_resultado_retorna_lista_vazia(client, escritor, novo_livro):
    novo_livro(escritor, "Qualquer")

    corpo = client.get("/livros", params={"nome": "inexistente"}).json()

    assert corpo["items"] == [] and corpo["total"] == 0


def test_curingas_do_sql_sao_tratados_como_texto(client, escritor, novo_livro):
    novo_livro(escritor, "Livro 100% real")
    novo_livro(escritor, "Outro livro")

    com_percentual = client.get("/livros", params={"nome": "%"}).json()
    com_sublinhado = client.get("/livros", params={"nome": "_"}).json()

    assert [l["Nome"] for l in com_percentual["items"]] == ["Livro 100% real"]
    assert com_sublinhado["total"] == 0


# =================================================================== detalhe


def test_detalhe_de_livro_disponivel_e_publico(client, escritor, novo_livro):
    livro = novo_livro(escritor)

    resposta = client.get(f"/livros/{livro['IDLivro']}")

    assert resposta.status_code == 200
    assert resposta.json()["Nome"] == livro["Nome"]
    assert resposta.json()["AutorNome"] == escritor.nome
    assert len(resposta.json()["Imagens"]) == 3


@pytest.mark.parametrize("quem", [None, "leitor", "outro_escritor"])
def test_detalhe_de_livro_oculto_retorna_404_para_quem_nao_pode_ver(client, escritor, novo_livro, request, quem):
    livro = novo_livro(escritor, disponivel=False)
    headers = request.getfixturevalue(quem).headers if quem else {}

    resposta = client.get(f"/livros/{livro['IDLivro']}", headers=headers)

    assert resposta.status_code == 404


@pytest.mark.parametrize("quem", ["escritor", "backoffice"])
def test_detalhe_de_livro_oculto_e_visivel_para_o_dono_e_o_backoffice(client, escritor, novo_livro, request, quem):
    livro = novo_livro(escritor, disponivel=False)
    usuario = request.getfixturevalue(quem)

    resposta = client.get(f"/livros/{livro['IDLivro']}", headers=usuario.headers)

    assert resposta.status_code == 200
    assert resposta.json()["Disponivel"] is False


def test_detalhe_de_livro_inexistente_retorna_404(client):
    assert client.get("/livros/99999").status_code == 404


def test_detalhe_com_id_nao_numerico_retorna_422(client):
    assert client.get("/livros/abc").status_code == 422


def test_token_invalido_no_detalhe_e_tratado_como_visitante(client, escritor, novo_livro):
    publico = novo_livro(escritor, "Publico")
    oculto = novo_livro(escritor, "Oculto", disponivel=False)
    headers = {"Authorization": "Bearer token-invalido"}

    assert client.get(f"/livros/{publico['IDLivro']}", headers=headers).status_code == 200
    assert client.get(f"/livros/{oculto['IDLivro']}", headers=headers).status_code == 404


# =================================================================== painel do escritor e do backoffice


def test_meus_livros_traz_so_os_do_escritor_inclusive_ocultos(client, escritor, outro_escritor, novo_livro):
    novo_livro(escritor, "Meu visivel")
    novo_livro(escritor, "Meu oculto", disponivel=False)
    novo_livro(outro_escritor, "De outro")

    corpo = client.get("/meus-livros", headers=escritor.headers).json()

    assert corpo["total"] == 2
    assert {l["Nome"] for l in corpo["items"]} == {"Meu visivel", "Meu oculto"}
    assert all(l["IDUsuario"] == escritor.id for l in corpo["items"])


def test_meus_livros_e_paginado(client, escritor, novo_livro):
    for numero in range(3):
        novo_livro(escritor, f"Livro {numero}")

    corpo = client.get("/meus-livros?page=2&page_size=2", headers=escritor.headers).json()

    assert corpo["total"] == 3
    assert len(corpo["items"]) == 1


@pytest.mark.parametrize("quem", ["leitor", "backoffice"])
def test_meus_livros_so_para_escritor(client, request, quem):
    usuario = request.getfixturevalue(quem)

    assert client.get("/meus-livros", headers=usuario.headers).status_code == 403


def test_publicacoes_traz_todos_os_livros_para_o_backoffice(client, backoffice, escritor, outro_escritor, novo_livro):
    novo_livro(escritor, "Do primeiro")
    novo_livro(outro_escritor, "Do segundo", disponivel=False)

    corpo = client.get("/publicacoes", headers=backoffice.headers).json()

    assert corpo["total"] == 2
    assert {l["Nome"] for l in corpo["items"]} == {"Do primeiro", "Do segundo"}


def test_publicacoes_filtra_por_autor_e_por_status(client, backoffice, criar_usuario, novo_livro):
    ana = criar_usuario(PerfilUsuario.ESCRITOR, login="ana", nome="Ana Autora")
    bia = criar_usuario(PerfilUsuario.ESCRITOR, login="bia", nome="Bia Autora")
    novo_livro(ana, "Ana visivel")
    novo_livro(ana, "Ana oculto", disponivel=False)
    novo_livro(bia, "Bia visivel")

    por_autor = client.get("/publicacoes", params={"autor": "ana"}, headers=backoffice.headers).json()
    ocultos = client.get("/publicacoes", params={"disponivel": "false"}, headers=backoffice.headers).json()
    visiveis_da_ana = client.get(
        "/publicacoes", params={"autor": "ana", "disponivel": "true"}, headers=backoffice.headers
    ).json()

    assert {l["Nome"] for l in por_autor["items"]} == {"Ana visivel", "Ana oculto"}
    assert [l["Nome"] for l in ocultos["items"]] == ["Ana oculto"]
    assert [l["Nome"] for l in visiveis_da_ana["items"]] == ["Ana visivel"]


@pytest.mark.parametrize("quem", ["leitor", "escritor"])
def test_publicacoes_so_para_backoffice(client, request, quem):
    usuario = request.getfixturevalue(quem)

    assert client.get("/publicacoes", headers=usuario.headers).status_code == 403
