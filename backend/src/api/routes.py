"""Rotas HTTP da API de predição."""

from typing import Literal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from src.schemas.aluno_schema import AlunoInput
from src.services.predicao_service import ErroPredicao, PredicaoService


class HealthResponse(BaseModel):
    """Contrato mínimo de disponibilidade da API."""

    status: Literal["ok"]
    model_loaded: bool


class PredicaoResponse(BaseModel):
    """Contrato público da predição."""

    model_config = ConfigDict(extra="forbid")

    classe: Literal["BOM_PAGADOR", "MAU_PAGADOR"]
    probabilidade_bom_pagador: float | None = Field(default=None, ge=0, le=1)
    probabilidade_mau_pagador: float | None = Field(default=None, ge=0, le=1)


def criar_router(predicao_service: PredicaoService) -> APIRouter:
    """Cria rotas com o serviço injetado, facilitando testes isolados."""

    router = APIRouter()

    @router.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok", model_loaded=True)

    @router.post(
        "/predict",
        response_model=PredicaoResponse,
        status_code=status.HTTP_200_OK,
    )
    def predict(payload: AlunoInput) -> PredicaoResponse:
        try:
            resultado = predicao_service.prever(payload)
        except ErroPredicao as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Não foi possível executar a predição",
            ) from exc

        return PredicaoResponse(**resultado.para_dict())

    return router
