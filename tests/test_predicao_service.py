"""Testes unitários do serviço sem depender do framework HTTP."""

from typing import Any

import pytest
from pydantic import ValidationError

from src.ml.preprocessador import ConstrutorDataFrameEntrada, FEATURE_COLUMNS
from src.services.predicao_service import PredicaoService


def payload_valido() -> dict[str, Any]:
    return {
        "IDADE": 25,
        "SEXO": "F",
        "ESTADO_CIVIL": "SOLTEIRO(A)",
        "CIDADE": "GOIANIA",
        "CURSO": "ADMINISTRACAO",
        "MODALIDADE_ENSINO": "PRESENCIAL",
        "PERIODO_CURSO": "NOTURNO",
        "TIPO_INGRESSO": "VESTIBULAR",
        "BENEFICIO_FINANCEIRO": "NENHUM",
        "BENEFICIO_FINANCEIRO_PERCENTUAL": 0,
        "DIA_VENCIMENTO_ESCOLHIDO": 10,
        "TRABALHA_ATUALMENTE": 1,
        "RESIDENCIA_PROPRIA_SIM_NAO": 0,
        "POSSUI_DEPENDENTES": 0,
        "RENDA_FAMILIAR": 3000,
        "VALOR_PARCELA_PREVISTA": 500,
        "VALOR_PARCELA_PREVISTA_COM_DESCONTO": 500,
        "COMPROMETIMENTO_RENDA": 16.67,
    }


class ModeloDuble:
    classes_ = ["BOM_PAGADOR", "MAU_PAGADOR"]

    def __init__(self) -> None:
        self.colunas_recebidas = None

    def predict(self, features):
        self.colunas_recebidas = list(features.columns)
        return ["MAU_PAGADOR"]

    def predict_proba(self, features):
        return [[0.2, 0.8]]


def criar_servico(modelo: Any | None = None) -> tuple[PredicaoService, ModeloDuble]:
    modelo_duble = modelo or ModeloDuble()
    return (
        PredicaoService(modelo_duble, ConstrutorDataFrameEntrada()),
        modelo_duble,
    )


def test_servico_injeta_modelo_e_retorna_probabilidades():
    service, modelo = criar_servico()

    resultado = service.prever(payload_valido())

    assert resultado.classe == "MAU_PAGADOR"
    assert resultado.probabilidade_bom_pagador == 0.2
    assert resultado.probabilidade_mau_pagador == 0.8
    assert modelo.colunas_recebidas == list(FEATURE_COLUMNS)


def test_servico_aceita_schema_validado():
    from src.schemas.aluno_schema import AlunoInput

    service, _ = criar_servico()
    resultado = service.prever(AlunoInput.model_validate(payload_valido()))

    assert resultado.classe == "MAU_PAGADOR"


def test_servico_rejeita_variavel_alvo():
    service, _ = criar_servico()
    payload = {**payload_valido(), "PERFIL_PAGADOR": "MAU_PAGADOR"}

    with pytest.raises(ValidationError):
        service.prever(payload)


def test_servico_rejeita_campo_obrigatorio_ausente():
    service, _ = criar_servico()
    payload = payload_valido()
    payload.pop("RENDA_FAMILIAR")

    with pytest.raises(ValidationError):
        service.prever(payload)


def test_servico_rejeita_invariante_financeira():
    service, _ = criar_servico()
    payload = {
        **payload_valido(),
        "VALOR_PARCELA_PREVISTA_COM_DESCONTO": 501,
    }

    with pytest.raises(ValidationError):
        service.prever(payload)
