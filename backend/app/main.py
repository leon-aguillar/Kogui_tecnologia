"""Ponto de entrada da API: CORS, tratadores de erro, /uploads, routers e Swagger.

Executar (dentro de backend/): uvicorn app.main:app --reload
Swagger em /docs, ReDoc em /redoc e OpenAPI em /openapi.json.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config.settings import get_settings
from app.errors.tratador_de_erros import registrar_tratadores
from app.routers.auth_router import router as auth_router
from app.routers.escritores_router import router as escritores_router
from app.routers.favoritos_router import router as favoritos_router
from app.routers.livros_gestao_router import router as livros_gestao_router
from app.routers.livros_publicos_router import router as livros_publicos_router


def criar_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Kogui — Plataforma de Publicação de Livros",
        description=(
            "API da plataforma de publicação de livros. "
            "Autenticação por token JWT (Bearer): obtenha o token em `POST /auth/login` "
            "e informe-o no botão **Authorize**."
        ),
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_lista,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    registrar_tratadores(app)

    # Imagens enviadas: backend/uploads/<arquivo> fica disponivel em /uploads/<arquivo>.
    pasta_uploads = settings.upload_path
    pasta_uploads.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=pasta_uploads), name="uploads")

    # Routers de negocio (um por parte).
    app.include_router(auth_router)
    app.include_router(escritores_router)
    app.include_router(livros_gestao_router)
    app.include_router(livros_publicos_router)
    app.include_router(favoritos_router)

    return app


app = criar_app()
