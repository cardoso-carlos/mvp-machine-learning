"""Testes do artefato aprovado contra o conjunto golden."""

from pathlib import Path

import joblib
import pandas as pd
import pytest
from sklearn.metrics import f1_score, recall_score


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "backend" / "model" / "pipeline_pagador.pkl"
GOLDEN_PATH = PROJECT_ROOT / "tests" / "fixtures" / "golden_test_pagador.csv"
TARGET_COLUMN = "PERFIL_PAGADOR"
EXPECTED_CLASSES = {"BOM_PAGADOR", "MAU_PAGADOR"}
F1_THRESHOLD = 0.70
RECALL_THRESHOLD = 0.50


@pytest.fixture(scope="module")
def modelo_aprovado():
    assert MODEL_PATH.is_file(), f"Modelo não encontrado: {MODEL_PATH}"
    return joblib.load(MODEL_PATH)


@pytest.fixture(scope="module")
def golden():
    assert GOLDEN_PATH.is_file(), f"Golden não encontrado: {GOLDEN_PATH}"
    return pd.read_csv(GOLDEN_PATH)


def test_golden_tem_schema_e_tamanho_esperados(golden):
    assert len(golden) == 10_000
    assert TARGET_COLUMN in golden.columns
    assert set(golden[TARGET_COLUMN].unique()) == EXPECTED_CLASSES
    assert len(golden.columns) == 19


def test_pipeline_retorna_somente_classes_permitidas(modelo_aprovado, golden):
    features = golden.drop(columns=[TARGET_COLUMN])
    previsoes = modelo_aprovado.predict(features)

    assert set(previsoes).issubset(EXPECTED_CLASSES)
    assert len(previsoes) == len(golden)


def test_pipeline_atende_f1_e_recall_no_golden(modelo_aprovado, golden):
    features = golden.drop(columns=[TARGET_COLUMN])
    valores_reais = golden[TARGET_COLUMN]
    previsoes = modelo_aprovado.predict(features)

    f1_mau = f1_score(
        valores_reais,
        previsoes,
        pos_label="MAU_PAGADOR",
        zero_division=0,
    )
    recall_mau = recall_score(
        valores_reais,
        previsoes,
        pos_label="MAU_PAGADOR",
        zero_division=0,
    )

    assert f1_mau >= F1_THRESHOLD
    assert recall_mau >= RECALL_THRESHOLD


def test_pipeline_oferece_probabilidades_consistentes(modelo_aprovado, golden):
    features = golden.drop(columns=[TARGET_COLUMN]).head(8)
    probabilidades = modelo_aprovado.predict_proba(features)

    assert probabilidades.shape == (8, 2)
    assert (probabilidades >= 0).all()
    assert (probabilidades <= 1).all()
    assert all(
        float(total) == pytest.approx(1)
        for total in probabilidades.sum(axis=1)
    )
