"""Métricas e thresholds oficiais do modelo aprovado."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


@dataclass(frozen=True)
class ThresholdsModelo:
    f1_mau_minimo: float = 0.70
    recall_mau_minimo: float = 0.50


@dataclass(frozen=True)
class MetricasModelo:
    accuracy: float
    precision_mau: float
    recall_mau: float
    f1_mau: float
    thresholds_atendidos: bool


class AvaliadorModelo:
    """Calcula as métricas da classe crítica e aplica os thresholds."""

    def __init__(self, thresholds: ThresholdsModelo | None = None) -> None:
        self._thresholds = thresholds or ThresholdsModelo()

    def avaliar(
        self,
        valores_reais: Sequence[Any],
        valores_previstos: Sequence[Any],
    ) -> MetricasModelo:
        f1_mau = f1_score(
            valores_reais,
            valores_previstos,
            pos_label="MAU_PAGADOR",
            zero_division=0,
        )
        recall_mau = recall_score(
            valores_reais,
            valores_previstos,
            pos_label="MAU_PAGADOR",
            zero_division=0,
        )
        return MetricasModelo(
            accuracy=float(accuracy_score(valores_reais, valores_previstos)),
            precision_mau=float(
                precision_score(
                    valores_reais,
                    valores_previstos,
                    pos_label="MAU_PAGADOR",
                    zero_division=0,
                )
            ),
            recall_mau=float(recall_mau),
            f1_mau=float(f1_mau),
            thresholds_atendidos=(
                f1_mau >= self._thresholds.f1_mau_minimo
                and recall_mau >= self._thresholds.recall_mau_minimo
            ),
        )
