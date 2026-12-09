<div align="center">

# Kogui · Plataforma de Publicação de Livros

Escritores publicam, leitores descobrem e favoritam, e o BackOffice administra tudo.<br>
API em **FastAPI**, interface em **Angular 19**, banco **PostgreSQL** (ou SQLite) e tudo sobe com **um comando** no Docker.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Angular](https://img.shields.io/badge/Angular-19-DD0031?logo=angular&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

</div>

Projeto desenvolvido para o **Teste Desenvolvedor FullStack da Kogui**. Este README reúne o necessário para **rodar** o sistema, **entender a arquitetura** e conhecer as **decisões técnicas** tomadas.

## Resumo do que foi entregue

### Requisitos obrigatórios

| Requisito do enunciado | Como foi atendido |
|---|---|
| **RF01** Cadastro de livros | Nome, Descrição e Imagens obrigatórios. Mínimo de 3 imagens validado no Back-End, na criação e na edição. Livro disponível ou indisponível. O autor é o escritor que publicou. |
| **RF02** Listagem pública e filtros | Catálogo acessível sem login, só com livros disponíveis. Filtros por nome e por autor. Busca com autocomplete enquanto o usuário digita. Paginação. |
| **RF03** Favoritos | O leitor autenticado favorita e remove livros e tem uma tela com a própria lista. |
| **RF04** Área do escritor | Login e senha. Lista exclusiva com os próprios livros, inclusive os indisponíveis. Criar, editar e alterar a visibilidade. |
| **RF05** BackOffice | Cadastro de escritores (e-mail, login e senha). Acesso e edição de todas as publicações, como o escritor. |
| **Perfis** | Visitante, Leitor (autocadastro), Escritor (cadastrado pelo BackOffice) e BackOffice (usuário inicial criado por seed). |
| **Regras de negócio e segurança** | Regras no Back-End. Autorização por perfil em cada endpoint. Senhas com hash bcrypt e autenticação por token JWT. Login e e-mail únicos. Erros padronizados com 400, 401, 403, 404 e 422. |
| **Requisitos técnicos** | API em FastAPI com Swagger/OpenAPI. Portal em Angular, responsivo para celular, tablet e desktop. Banco com estrutura criada por migrations (Alembic). Repositório dividido em `backend/` e `frontend/`. |
| **Modelo de dados (UML)** | Entidades, atributos e chaves idênticos ao diagrama, em PascalCase. Chave composta em `Favorito` e composição `Livro` e `ImagemLivro`. |
| **Entregáveis** | Repositório público no GitHub. Este README, com pré-requisitos, passo a passo, credenciais do BackOffice, decisões técnicas e os diferenciais. |

### Diferenciais

| Item | Situação |
|---|---|
| API dockerizada (Dockerfile e docker-compose) | Entregue. O sistema inteiro sobe com um comando. |
| PostgreSQL dockerizado no lugar do SQLite | Entregue, com volume, healthcheck e migrations automáticas. O SQLite continua funcionando para quem roda sem Docker. |
| Documentação da API e do Portal em PDF (ISO/IEC/IEEE 15026-4) | Entregue, na pasta `docs/`. |
| Testes automatizados | 154 testes no Back-End: autenticação, autorização por perfil, regra das 3 imagens, upload, visibilidade, favoritos, filtros e erros. A mesma suíte roda em PostgreSQL e em SQLite. |
| Seed de dados para demonstração | BackOffice, 3 escritores, 1 leitor com 3 favoritos e 10 livros com imagens (3 indisponíveis). Idempotente. |
| Variáveis de ambiente | Toda configuração vem do `.env`; nenhum segredo no código. |
| Commits organizados | Histórico por etapa do projeto. |

---

## Pré-requisitos

Há dois jeitos de executar o projeto. Escolha um:

| Modo | O que precisa estar instalado | Como conferir |
|---|---|---|
| **Docker** (recomendado) | Git e [Docker Desktop](https://www.docker.com/products/docker-desktop/) (ou Docker Engine com Compose v2) | `git --version` · `docker --version` · `docker compose version` |
| **Sem Docker** | Git, Python 3.13 ou superior, Node.js 20 ou 22 (22 recomendado; são as versões suportadas pelo Angular 19), npm e Angular CLI 19 (instalado pelo `npm install`, ver abaixo) | `git --version` · `python --version` · `node --version` · `npm --version` · `npx ng version` (dentro de `frontend/`, após o `npm install`) |

**Angular CLI:** não precisa instalar globalmente. Ele é dependência de desenvolvimento do projeto (`@angular/cli` 19 no `frontend/package.json`) e vem com o `npm install`. O `npm start` já usa essa versão local, e isso evita conflito com um Angular CLI de outra versão instalado na máquina. No modo Docker nada disso é necessário, porque o Front-End é compilado dentro do contêiner.

Portas livres: `4200` (Portal), `8000` (API) e, no Docker, `5432` (PostgreSQL). Os comandos servem para PowerShell (Windows), Git Bash, Linux e macOS; onde há diferença entre sistemas (ativar o ambiente virtual), a variante está indicada ao lado.

---

## Início rápido (Docker)

Com o Docker instalado, nada mais precisa estar na máquina.

```bash
git clone https://github.com/leon-aguillar/Kogui_tecnologia.git
cd Kogui_tecnologia
cp .env.example .env
docker compose up --build
```

A primeira execução baixa as imagens e compila o Front-End (alguns minutos). Quando os três serviços estiverem em execução, abra:

| O quê | Endereço |
|---|---|
| **Portal** (interface) | http://localhost:4200 |
| **Swagger** (documentação interativa da API, que roda na porta 8000) | http://localhost:8000/docs |

O contêiner da API aplica as migrations e cria o usuário BackOffice e os dados de demonstração automaticamente. Não há nenhum passo manual de banco de dados.

### Contas de teste

| Perfil | Login | Senha |
|---|---|---|
| **BackOffice** (administrador) | `admin` | `kogui123` |
| Escritor | `ana.souza`, `bruno.lima` ou `carla.dias` | `demo123` |
| Leitor (já com 3 livros nos favoritos) | `leitor.demo` | `demo123` |

A senha do administrador vem de `ADMIN_SENHA` no `.env` (o valor acima é o do `.env.example`). Qualquer pessoa também pode criar uma conta de **leitor** em `/cadastro`.

### Comandos úteis

```powershell
docker compose up --build -d     # sobe em segundo plano
docker compose logs -f api       # acompanha os logs da API
docker compose down              # para tudo (mantém os dados)
docker compose down -v           # para tudo e APAGA banco e imagens enviadas (recomeça do zero)
docker compose run --rm tests    # roda os testes no PostgreSQL (detalhes em "Testes")
```

---

## Funcionalidades por perfil

| Perfil | Como entra | O que pode fazer |
|---|---|---|
| **Visitante** | sem login | Ver o catálogo de livros disponíveis; filtrar por nome e autor; busca com autocomplete; ver detalhes. |
| **Leitor** | autocadastro | Tudo do visitante, mais favoritar e desfavoritar livros e ver a própria lista de favoritos. |
| **Escritor** | cadastrado pelo BackOffice | Publicar, editar e ocultar/exibir **apenas os próprios livros**; ver a lista própria, inclusive os indisponíveis. |
| **BackOffice** | usuário inicial (seed) | Cadastrar escritores e editar **qualquer** publicação, com as mesmas ações do escritor. |

**Regras de negócio** (todas validadas no Back-End):

- Livro exige **Nome**, **Descrição** e **no mínimo 3 imagens** (PNG, JPG ou WebP, até 5 MB cada, conferidas pelo conteúdo do arquivo e não só pela extensão).
- Livro indisponível não aparece para visitantes e leitores (nem na lista, nem na busca, nem no detalhe).
- Login e e-mail são únicos. Senhas são guardadas com hash bcrypt. Autenticação por token JWT.
- Autorização por perfil em cada endpoint; erros padronizados com 400, 401, 403, 404 e 422.

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| API | Python 3.13 · FastAPI · SQLAlchemy 2 · Alembic · Pydantic v2 · python-jose (JWT) · bcrypt |
| Portal | Angular 19 (componentes standalone, signals, rotas com lazy loading, formulários reativos) · Bootstrap Icons |
| Banco | PostgreSQL 17 (Docker) ou SQLite (execução local) |
| Infra | Docker · Docker Compose · Nginx (serve o Front-End) |
| Testes | pytest · FastAPI TestClient · 154 testes |

Bibliotecas auxiliares e por que foram usadas: [Decisões técnicas](#decisões-técnicas-e-premissas).

---

## Rodando sem Docker

Use este caminho se preferir executar Back-End e Front-End direto na máquina. O banco é **SQLite** (um arquivo, sem instalar nada).

### 1. Back-End (porta 8000)

```powershell
git clone https://github.com/leon-aguillar/Kogui_tecnologia.git   # se ainda não clonou
cd Kogui_tecnologia/backend
python -m venv .venv
.venv\Scripts\Activate.ps1                 # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head                       # cria as tabelas
python -m seed.criar_backoffice_inicial    # cria o usuário BackOffice
python -m seed.criar_dados_demo            # (opcional) escritores, leitor, livros e favoritos de exemplo
uvicorn app.main:app --reload
```

> Rode os comandos **de dentro da pasta `backend/`** (os seeds e o Alembic dependem disso).
> Se o PowerShell bloquear a ativação do ambiente virtual: `Set-ExecutionPolicy -Scope Process Bypass`.
> No Linux e no macOS, se o comando `python` não existir, use `python3`.

A API roda na porta 8000 e o Swagger (documentação interativa) fica em http://localhost:8000/docs. O login do BackOffice é `admin` com a senha definida em `ADMIN_SENHA` no `backend/.env` (`kogui123` no exemplo).

### 2. Front-End (porta 4200)

Em outro terminal:

```powershell
cd frontend
npm install
npm start
```

Abra http://localhost:4200. O Portal espera a API em `http://localhost:8000` (definido em `frontend/src/environments/environment.ts`).

### Usando PostgreSQL sem Docker (opcional)

Instale o driver (`pip install "psycopg[binary]"`) e troque `DATABASE_URL` no `backend/.env`:
`postgresql+psycopg://usuario:senha@localhost:5432/kogui`. O resto do passo a passo é igual.

---

## Variáveis de ambiente

Nenhum segredo está no código. Há dois arquivos de exemplo: `.env.example` (raiz, usado pelo Docker) e `backend/.env.example` (execução local). Copie cada um para `.env`; os arquivos `.env` **não vão para o Git**.

| Variável | Para que serve | Exemplo / padrão |
|---|---|---|
| `JWT_SECRET` | Segredo que assina os tokens. **Obrigatório**: sem ele a API não inicia. | gerar com `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `JWT_EXPIRE_MINUTES` | Validade do token | `60` |
| `DATABASE_URL` | Banco da API (local) | `sqlite:///./kogui.db` |
| `CORS_ORIGINS` | Origens liberadas, separadas por vírgula | `http://localhost:4200` |
| `UPLOAD_DIR` | Pasta das imagens enviadas | `uploads` |
| `ADMIN_NOME`, `ADMIN_EMAIL`, `ADMIN_LOGIN`, `ADMIN_SENHA` | Usuário BackOffice criado pelo seed | `admin` / `kogui123` |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DB_PORT` | Banco do Docker (só letras e números na senha) | `kogui` / `kogui` / … / `5432` |
| `SEED_DEMO` | `true` cria escritores, leitor, livros e favoritos de exemplo ao subir (idempotente) | `true` |
| `API_URL` | Endereço da API **como o navegador a enxerga** (gravado ao compilar o Front-End) | `http://localhost:8000` |

---

## Arquitetura

### Contêineres e rede (Docker)

O navegador fala com o Nginx (Portal) e diretamente com a API; só a API acessa o banco.

```mermaid
flowchart LR
    U(["Usuário<br/>navegador"])
    subgraph compose["docker compose"]
        W["web<br/>Nginx + Angular<br/>porta 4200"]
        A["api<br/>FastAPI + Uvicorn<br/>porta 8000"]
        D[("db<br/>PostgreSQL 17<br/>127.0.0.1:5432")]
    end
    V1[/"volume uploads<br/>imagens dos livros"/]
    V2[/"volume pgdata<br/>dados do banco"/]
    U -- "HTTP :4200 (HTML, JS, CSS)" --> W
    U -- "HTTP :8000 (JSON + /uploads)" --> A
    A -- "SQL" --> D
    A --- V1
    D --- V2
```

Ordem de subida: `db` (com healthcheck) → `api` (migrations, seed e healthcheck) → `web`.

### Back-End em camadas

```mermaid
flowchart TB
    R["routers<br/>só HTTP: rotas, schemas, status"] --> S["services<br/>regras de negócio (não conhecem HTTP)"]
    S --> P["repositories<br/>consultas ao banco"]
    P --> M[("models + banco<br/>SQLAlchemy / Alembic")]
    R -. "exigir_perfil (401 / 403)" .- Auth["dependencies<br/>token JWT e perfil"]
    S -. "exceções de domínio" .-> E["tratador_de_erros<br/>vira JSON {detail}"]
```

Cada camada tem uma responsabilidade: a rota não decide regra, o service não conhece HTTP e o repositório só consulta. Uma regra nova altera um único lugar.

### Modelo de dados

Idêntico ao UML do enunciado (PascalCase, `ID` + Entidade). Nenhuma coluna foi adicionada.

```mermaid
erDiagram
    Usuario ||--o{ Livro : publica
    Usuario ||--o{ Favorito : favorita
    Livro ||--o{ Favorito : "é favoritado"
    Livro ||--|{ ImagemLivro : "possui (mínimo de 3)"

    Usuario {
        int IDUsuario PK
        string Nome
        string Email UK
        string Login UK
        string SenhaHash
        string Perfil "LEITOR, ESCRITOR ou BACKOFFICE"
        bool Ativo
        datetime CriadoEm
    }
    Livro {
        int IDLivro PK
        string Nome
        text Descricao
        bool Disponivel
        int IDUsuario FK
        datetime CriadoEm
        datetime AtualizadoEm
    }
    ImagemLivro {
        int IDImagemLivro PK
        int IDLivro FK
        string Caminho
        int Ordem
    }
    Favorito {
        int IDUsuario PK, FK
        int IDLivro PK, FK
        datetime CriadoEm
    }
```

`Favorito` tem chave composta `(IDUsuario, IDLivro)`, o que impede favoritos duplicados. Ao apagar um livro, suas imagens e favoritos saem junto (composição).

### Publicar um livro (fluxo com validações)

```mermaid
sequenceDiagram
    actor E as Escritor
    participant P as Portal (Angular)
    participant A as API (FastAPI)
    participant D as Banco
    E->>P: preenche o formulário e escolhe as imagens
    P->>A: POST /livros (multipart + token)
    A->>A: valida token e perfil (401 / 403)
    A->>A: valida nome, descrição e arquivos (tipo, tamanho, mínimo de 3)
    alt dados inválidos
        A-->>P: 422 {"detail": "..."}
        P-->>E: mostra a mensagem
    else válido
        A->>A: grava as imagens em disco
        A->>D: grava livro e imagens (commit)
        A-->>P: 201 com o livro
        P-->>E: aviso de sucesso
    end
```

Se o commit falhar, os arquivos já gravados são apagados; nunca sobra imagem órfã nem livro pela metade.

### Estrutura de pastas

```text
.
├── backend/
│   ├── app/
│   │   ├── access_token/   # geração e validação do JWT
│   │   ├── config/         # configurações lidas do .env
│   │   ├── database/       # conexão e base dos models
│   │   ├── routers/        # rotas HTTP (auth, escritores, livros, favoritos)
│   │   ├── services/       # regras de negócio
│   │   ├── repositories/   # acesso a dados
│   │   ├── models/         # tabelas (SQLAlchemy)
│   │   ├── schemas/        # entrada e saída da API (Pydantic)
│   │   ├── dependencies/   # autenticação, perfil, paginação
│   │   ├── security/       # hash de senha
│   │   ├── errors/         # exceções de domínio e respostas de erro
│   │   └── storage/        # validação e gravação de imagens
│   ├── migrations/         # Alembic (estrutura do banco)
│   ├── seed/               # BackOffice inicial e dados de demonstração
│   ├── tests/              # 154 testes (pytest)
│   └── Dockerfile
├── frontend/
│   ├── src/app/
│   │   ├── core/           # auth (guards, interceptor), serviços HTTP, modelos
│   │   ├── features/       # telas: catálogo, detalhe, favoritos, painel, login
│   │   ├── layouts/        # layout público e layout do painel
│   │   └── shared/         # componentes reutilizáveis (busca, card, modal...)
│   ├── nginx.conf
│   └── Dockerfile
├── docs/                   # documentação da API e do Portal em PDF (ISO/IEC/IEEE 15026-4)
├── docker-compose.yml
└── .env.example
```

---

## API

Documentação completa e testável em **http://localhost:8000/docs** (Swagger) ou `/redoc`. Resumo:

| Método e rota | Quem acessa | O que faz |
|---|---|---|
| `POST /auth/login` | público | Entra e recebe o token JWT |
| `POST /auth/cadastro` | público | Autocadastro de leitor |
| `GET /livros` | público | Catálogo (só disponíveis). Filtros: `nome`, `autor`, `busca` |
| `GET /livros/{id}` | público (token opcional) | Detalhe; livro oculto só para o dono e o BackOffice |
| `POST /livros` | escritor | Publica livro (multipart) |
| `PUT /livros/{id}` | dono ou BackOffice | Edita livro e imagens |
| `PATCH /livros/{id}/visibilidade` | dono ou BackOffice | Exibe ou oculta |
| `GET /meus-livros` | escritor | Os próprios livros (inclusive ocultos) |
| `GET /publicacoes` | BackOffice | Todos os livros |
| `GET/POST /escritores` | BackOffice | Lista e cadastra escritores |
| `GET /favoritos` | leitor | Lista de favoritos |
| `PUT/DELETE /favoritos/{id}` | leitor | Favorita e remove (idempotentes) |

Convenções: token em `Authorization: Bearer <token>`; listas paginadas com `?page=1&page_size=12` (máximo 50), exceto `GET /favoritos`, que devolve a lista completa; erros sempre em `{"detail": ...}`; imagens servidas em `/uploads/<arquivo>`. O PDF em [`docs/`](docs/Kogui_Documentacao_API_Portal_ISO15026-4.pdf) detalha cada rota, código de resposta e exemplo.

---

## Testes

A mesma suíte roda em **PostgreSQL** ou em **SQLite**. O banco é escolhido pelo comando:

| Onde | Banco | Comando (na raiz do projeto, com o `.env` criado) |
|---|---|---|
| Docker | PostgreSQL | `docker compose run --rm tests` |
| Docker | SQLite | `docker compose run --rm tests --db sqlite` |

Sem Docker, dentro de `backend/` com o ambiente virtual ativo (ver [Rodando sem Docker](#rodando-sem-docker)):

```powershell
python -m pytest -q                  # SQLite (padrão, nada a instalar)
python -m pytest -q --db postgres    # PostgreSQL em localhost (requer: pip install "psycopg[binary]" e docker compose up -d db)
```

O cabeçalho da execução mostra o banco em uso (`banco dos testes: postgres`). Resultado esperado nos dois: **154 passed**. Cobrem autenticação (token inválido, expirado, adulterado), autorização por perfil, regra das 3 imagens, upload, visibilidade, favoritos, filtros e formato dos erros.

Os testes **nunca tocam nos seus dados**. No SQLite usam um arquivo temporário. No PostgreSQL usam um banco separado, `kogui_test` (o nome do `POSTGRES_DB` com o sufixo `_test`), criado automaticamente na primeira execução. A suíte se recusa a rodar em qualquer banco cujo nome não termine em `_test`, porque cada teste apaga e recria as tabelas.

---

## Decisões técnicas e premissas

| Decisão | Por quê | Custo ou alternativa |
|---|---|---|
| **Regras no Back-End, em camadas** (routers → services → repositories) | O enunciado exige que o Front-End não seja a única barreira; camadas deixam cada regra em um lugar testável. | Mais arquivos do que um CRUD direto no router. |
| **PostgreSQL no Docker, SQLite no uso local** | Atende o diferencial D2 e mantém o requisito original (SQLite) para quem roda sem Docker. O mesmo código e as mesmas migrations rodam nos dois. | O driver do Postgres (`psycopg`) é instalado só na imagem Docker. |
| **Uma suíte de testes, dois bancos** (`--db sqlite` ou `--db postgres`) | Prova que o código funciona nos dois bancos sem duplicar testes. O Postgres é mais rígido (tipos, fuso horário, chaves estrangeiras) e pega erros que o SQLite deixaria passar. | No Postgres a suíte é um pouco mais lenta, pois recria as tabelas a cada teste. |
| **Alembic para o schema** | Estrutura versionada e reproduzível, igual no SQLite e no Postgres. | Uma migration inicial única, por ser projeto novo. |
| **JWT (HS256) com perfil lido do banco** | Token simples, sem estado. Ler o perfil e o estado "ativo" do banco a cada requisição evita que um token antigo conceda permissão. | Não há revogação de token antes de expirar (60 min). |
| **bcrypt direto** | Hash de senha com salt, padrão consolidado. | Senhas acima de 72 bytes são truncadas (limite do algoritmo). |
| **Imagens validadas pelo conteúdo** (assinatura PNG/JPG/WebP, até 5 MB) | Um arquivo renomeado para `.png` não passa. | Não redimensiona nem gera miniaturas. |
| **Imagens em disco (volume) e caminho no banco** | Simples e suficiente. O modelo do UML guarda `Caminho`. | Em produção real, usaria armazenamento de objetos (por exemplo, S3). |
| **Seed idempotente** | Pode rodar várias vezes sem duplicar; o BackOffice nasce sempre. Os favoritos de exemplo só são criados junto com o leitor demo, para que um favorito removido não volte quando a API reinicia. | A senha do admin não é atualizada se ele já existir. Num banco antigo, sem favoritos de exemplo, eles só aparecem depois de recomeçar com `docker compose down -v`. |
| **Angular standalone + signals, sem biblioteca de UI** | Menos dependências e design próprio (responsivo em 480, 640, 768, 992 e 1200 px). | Mais CSS escrito à mão. |
| **Imagem Docker sem root, com healthchecks** | Boas práticas de segurança e subida ordenada. | — |

**Premissas** (onde o enunciado permite interpretação):

- Somente o perfil **LEITOR** favorita livros (o enunciado atribui favoritos ao leitor).
- Se um livro favoritado for ocultado, ele some da lista do leitor, mas o leitor ainda consegue removê-lo dos favoritos.
- Livro oculto responde **404** (e não 403) para quem não pode vê-lo, para não revelar que existe.
- O escritor e o BackOffice usam a mesma regra de edição; o BackOffice **não** muda o autor original do livro.
- O autocadastro cria sempre um **LEITOR**, ignorando qualquer perfil enviado no corpo da requisição.
- O banco segue o UML sem colunas extras. Foram acrescentadas apenas restrições de integridade (CHECK do perfil, chaves estrangeiras com cascade).

---

## Diferenciais e onde encontrá-los

| Item do enunciado | Status | Onde |
|---|---|---|
| **D1** API dockerizada (Dockerfile e docker-compose) | Feito | `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml` · [Início rápido](#início-rápido-docker) |
| **D2** PostgreSQL dockerizado no lugar do SQLite | Feito | serviço `db` no `docker-compose.yml` (volume `pgdata`, healthcheck) |
| **D3** Documentação da API e do Portal em PDF (ISO/IEC/IEEE 15026-4) | Feito | [`docs/Kogui_Documentacao_API_Portal_ISO15026-4.pdf`](docs/Kogui_Documentacao_API_Portal_ISO15026-4.pdf) |
| Testes automatizados | 154 testes no Back-End, em PostgreSQL e SQLite | `backend/tests` · serviço `tests` no `docker-compose.yml` · [Testes](#testes) |
| Seed de dados para demonstração | Feito | `backend/seed/` · variável `SEED_DEMO` |
| Variáveis de ambiente | Feito | `.env.example` · [Variáveis de ambiente](#variáveis-de-ambiente) |
| Commits organizados | Histórico no Git | `git log --oneline` |

O PDF segue a estrutura da ISO/IEC/IEEE 15026-4 (afirmações de garantia com evidências), mas **não é uma certificação**. Isso está declarado no próprio documento.

---

## Problemas comuns

| Sintoma | Causa e solução |
|---|---|
| `docker compose up` falha pedindo para criar o arquivo .env | Falta copiar o exemplo: `cp .env.example .env`. |
| Porta `4200`, `8000` ou `5432` já em uso | Feche o programa que a usa. Para o Postgres, mude `DB_PORT` no `.env`. |
| Portal abre mas mostra "Não foi possível conectar à API" | A API ainda está subindo (aguarde ~30 s) ou `API_URL`/`CORS_ORIGINS` não batem com o endereço que você usa. Depois de mudar `API_URL`, rode `docker compose up --build`. |
| Mudei `ADMIN_SENHA` e a senha antiga continua valendo | O seed não altera um admin que já existe. Recomece com `docker compose down -v` e suba de novo. |
| `No module named 'seed'` (execução local) | O comando foi rodado fora da pasta `backend/`. Use `cd backend` antes. |
| `JWT_SECRET Field required` ao iniciar a API local | Falta o `backend/.env`. Copie de `backend/.env.example`. |
| PowerShell não ativa o ambiente virtual | `Set-ExecutionPolicy -Scope Process Bypass` e tente de novo. |
| Quero recomeçar com banco limpo | `docker compose down -v` e depois `docker compose up --build`. |

---

## Autor

**Leon Aguillar** · [github.com/leon-aguillar](https://github.com/leon-aguillar)

Repositório: https://github.com/leon-aguillar/Kogui_tecnologia
