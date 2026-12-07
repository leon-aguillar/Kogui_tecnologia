# kogui — Front-end (Angular)

Interface da Plataforma de Publicação de Livros (Teste FullStack Kogui).
Angular 19 (standalone components, control flow `@if/@for`, signals), CSS puro com tokens `--kg-*`
e Bootstrap Icons 1.11.3. Sem Angular Material, PrimeNG ou Tailwind.

## Pré-requisitos

- Node.js 20+ e npm
- API FastAPI em execução (por padrão `http://localhost:8000`)

## Executar

```bash
cd frontend
npm install
npm start          # http://localhost:4200
npm run build      # saída em dist/kogui-frontend
```

A URL da API fica em `src/environments/environment.ts` (`apiUrl`). A API já libera CORS para `http://localhost:4200` (variável `CORS_ORIGINS`).

## Design system

- `src/styles.css` concentra os tokens `--kg-*` e os estilos globais (layouts, botões, formulários, cards, tabelas, badges, dropzone, skeleton).
- Fontes (Source Serif 4, IBM Plex Sans/Mono) vêm do `@import` do próprio `styles.css`; os ícones, do pacote `bootstrap-icons` (ver `angular.json`).
- Nenhum `style="..."` nos templates. Os `.css` de componente usam somente variáveis `--kg-*`.

## Rotas

| Rota | Acesso | Tela |
|---|---|---|
| `/` | público | Catálogo (grid 2:3, busca com autocomplete, paginação) |
| `/livros/:id` | público | Detalhe com galeria ordenada por `Ordem` |
| `/favoritos` | `LEITOR` | Meus favoritos |
| `/login`, `/cadastro` | visitante | Login único e autocadastro de leitor |
| `/painel/livros` | `ESCRITOR` | Meus livros (inclui indisponíveis, alternar visibilidade) |
| `/painel/livros/novo` | `ESCRITOR` | Novo livro |
| `/painel/livros/:id/editar` | `ESCRITOR`, `BACKOFFICE` | Editar livro |
| `/painel/publicacoes` | `BACKOFFICE` | Todas as publicações (filtro por autor/status) |
| `/painel/escritores` | `BACKOFFICE` | Lista + modal de cadastro (`?novo=1` abre o modal) |

Guards por perfil em `core/auth/auth.guards.ts`; interceptor JWT em `core/auth/auth.interceptor.ts`
(401 com sessão ativa → logout + redirecionamento ao login).

## Estrutura

```
src/app
├── app.component.ts · app.config.ts · app.routes.ts
├── core/
│   ├── models/     usuario.model · livro.model · pagina.model
│   ├── auth/       auth.service · auth.interceptor · auth.guards · perfil-labels
│   ├── services/   books.service · favorites.service · writers.service
│   ├── http/       api-error
│   ├── feedback/   toast.service
│   └── utils/      book-utils
├── layouts/        public-layout (navbar) · panel-layout (sidebar/drawer)
├── shared/         book-card · favorite-button · search-box · pagination · modal ·
│                   empty-state · page-header · spinner · skeletons · toast-container
└── features/
    ├── auth/       login · register
    ├── catalog · book-detail · favorites
    ├── panel/      my-books · all-books · book-table · book-form · image-uploader · writers
    └── errors/     forbidden · not-found
```

Cada componente fica na própria pasta, com `.ts`, `.html` e `.css` lado a lado quando há template ou estilo externo.
Dois estilos são compartilhados: `features/auth/auth.css` (login e cadastro) e `features/panel/panel-page.css` (listagens do painel).

## Integração com a API

Endpoints consumidos pelo front, implementados em `core/services/*.service.ts` (a documentação completa está no Swagger da API, em `/docs`).
Campos de entidades seguem o PascalCase do modelo UML; envelopes e query params usam snake_case.

| Método e rota | Descrição |
|---|---|
| `POST /auth/login` `{Login, Senha}` | → `{access_token, token_type, usuario}` |
| `POST /auth/cadastro` `{Nome, Email, Login, Senha}` | autocadastro de `LEITOR` |
| `GET /livros?page&page_size&nome&autor&busca` | → `{items, total, page, page_size}`; só disponíveis; `busca` = nome OU autor |
| `GET /livros/{id}` | livro com `AutorNome` e `Imagens[]`; devolve indisponíveis ao dono/BackOffice |
| `GET /meus-livros?page&page_size` | livros do escritor autenticado |
| `GET /publicacoes?page&page_size&autor&disponivel` | todos os livros (BackOffice) |
| `POST /livros`, `PUT /livros/{id}` | `multipart/form-data` (ver abaixo) |
| `PATCH /livros/{id}/visibilidade` `{Disponivel}` | → livro atualizado |
| `GET /favoritos` | → `Livro[]` do leitor |
| `PUT` / `DELETE /favoritos/{id}` | favoritar / desfavoritar (204) |
| `GET /escritores?page&page_size`, `POST /escritores` | BackOffice |

**Formulário de livro (multipart):** `Nome`, `Descricao`, `Disponivel` (`true`/`false`), `Imagens` (um ou mais arquivos novos)
e `Ordem`, um JSON com a sequência final das imagens, por exemplo `["existente:12","nova:0","existente:15"]`
(`existente:<IDImagemLivro>` mantém a imagem; `nova:<índice>` aponta para o arquivo na ordem enviada).
Imagens existentes ausentes de `Ordem` são removidas pela API. `Caminho` é resolvido contra `apiUrl`.

**Erros:** o front lê `detail` no padrão FastAPI (texto ou lista de validações do 422, mapeada por campo) e
cai em mensagens padrão para 400/401/403/404/422/5xx e falha de rede.

## Premissas

- A validação de mínimo de 3 imagens, unicidade de login/e-mail e autorização por perfil é da API; o front apenas orienta e exibe o retorno.
- Favoritos são carregados uma vez para o leitor logado e atualizados de forma otimista (com rollback em erro).
- A sessão (token + usuário) fica em `localStorage`; token expirado é descartado ao abrir a aplicação.
