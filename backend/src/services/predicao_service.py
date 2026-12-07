"""Caso de uso de predição, independente do framework HTTP."""

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

from src.domain.interfaces import ConstrutorEntrada, ModeloPreditivo
from src.schemas.aluno_schema import AlunoInput


CLASSES_PERMITIDAS = frozenset({"BOM_PAGADOR", "MAU_PAGADOR"})


class ErroPredicao(RuntimeError):
    """Erro ao executar ou interpretar uma predição."""


@dataclass(frozen=True)
class ResultadoPredicao:
    classe: str
    probabilidade_bom_pagador: float | None = None
    probabilidade_mau_pagador: float | None = None

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


class PredicaoService:
    """Orquestra validação, adaptação da entrada e inferência."""

    def __init__(
        self,
        modelo: ModeloPreditivo,
        construtor_entrada: ConstrutorEntrada,
    ) -> None:
        self._modelo = modelo
        self._construtor_entrada = construtor_entrada

    def prever(
        self,
        entrada: AlunoInput | Mapping[str, Any],
    ) -> ResultadoPredicao:
        aluno = (
            entrada
            if isinstance(entrada, AlunoInput)
            else AlunoInput.model_validate(entrada)
        )
        features = self._construtor_entrada.construir(aluno.para_features())

        try:
            previsoes = self._modelo.predict(features)
        except Exception as exc:  # noqa: BLE001 - limite do caso de uso
            raise ErroPredicao("Falha ao executar a predição") from exc

        classe = self._extrair_classe(previsoes)
        probabilidades = self._extrair_probabilidades(features)
        return ResultadoPredicao(classe=classe, **probabilidades)

    @staticmethod
    def _extrair_classe(previsoes: Sequence[Any]) -> str:
        if len(previsoes) != 1:
            raise ErroPredicao("O modelo deveria retornar uma única predição")
        classe = str(previsoes[0])
        if classe not in CLASSES_PERMITIDAS:
            raise ErroPredicao(f"Classe retornada não permitida: {classe}")
        return classe

    def _extrair_probabilidades(
        self,
        features: Any,
    ) -> dict[str, float | None]:
        predict_proba = getattr(self._modelo, "predict_proba", None)
        classes = getattr(self._modelo, "classes_", None)
        if not callable(predict_proba) or classes is None:
            return {
                "probabilidade_bom_pagador": None,
                "probabilidade_mau_pagador": None,
            }

        try:
            probabilidades = predict_proba(features)[0]
            por_classe = {
                str(classe): float(probabilidade)
                for classe, probabilidade in zip(classes, probabilidades)
            }
        except Exception as exc:  # noqa: BLE001 - limite do caso de uso
            raise ErroPredicao("Falha ao calcular probabilidades") from exc

        return {
            "probabilidade_bom_pagador": por_classe.get("BOM_PAGADOR"),
            "probabilidade_mau_pagador": por_classe.get("MAU_PAGADOR"),
        }
