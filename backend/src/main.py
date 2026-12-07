"""Composition Root da API e montagem das dependências."""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import criar_router
from src.ml.carregador import CarregadorModeloCache
from src.ml.persistencia import RepositorioJoblibAprovado
from src.ml.preprocessador import ConstrutorDataFrameEntrada
from src.services.predicao_service import PredicaoService


def criar_servico_padrao() -> PredicaoService:
    """Monta o serviço com o único artefato aprovado do projeto."""

    backend_root = Path(__file__).resolve().parents[1]
    repositorio = RepositorioJoblibAprovado(backend_root / "model")
    modelo = CarregadorModeloCache(repositorio).obter()
    return PredicaoService(modelo, ConstrutorDataFrameEntrada())


def criar_app(predicao_service: PredicaoService | None = None) -> FastAPI:
    """Cria a aplicação e permite injetar um serviço nos testes."""

    service = predicao_service or criar_servico_padrao()
    app = FastAPI(
        title="MVP — Classificação de Pagador",
        version="1.0.0",
    )
    configured_origins = os.getenv(
        "MVP_ALLOWED_ORIGINS",
        "http://localhost:5500,http://127.0.0.1:5500",
    )
    allowed_origins = [
        origin.strip()
        for origin in configured_origins.split(",")
        if origin.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    app.state.predicao_service = service
    app.include_router(criar_router(service))
    return app


app = criar_app()
