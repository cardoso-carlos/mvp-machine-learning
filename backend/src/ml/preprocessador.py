"""Adaptação da entrada validada para o Pipeline embarcado."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import pandas as pd


FEATURE_COLUMNS: tuple[str, ...] = (
    "IDADE",
    "SEXO",
    "ESTADO_CIVIL",
    "CIDADE",
    "CURSO",
    "MODALIDADE_ENSINO",
    "PERIODO_CURSO",
    "TIPO_INGRESSO",
    "BENEFICIO_FINANCEIRO",
    "BENEFICIO_FINANCEIRO_PERCENTUAL",
    "DIA_VENCIMENTO_ESCOLHIDO",
    "TRABALHA_ATUALMENTE",
    "RESIDENCIA_PROPRIA_SIM_NAO",
    "POSSUI_DEPENDENTES",
    "RENDA_FAMILIAR",
    "VALOR_PARCELA_PREVISTA",
    "VALOR_PARCELA_PREVISTA_COM_DESCONTO",
    "COMPROMETIMENTO_RENDA",
)


class ErroConstrucaoEntrada(ValueError):
    """Indica divergência entre o payload e o contrato de features."""


@dataclass(frozen=True)
class ConstrutorDataFrameEntrada:
    """Mantém a ordem e o conjunto exato de features do Pipeline."""

    colunas: tuple[str, ...] = FEATURE_COLUMNS

    def construir(self, valores: Mapping[str, Any]) -> pd.DataFrame:
        chaves = set(valores)
        esperadas = set(self.colunas)
        ausentes = esperadas - chaves
        desconhecidas = chaves - esperadas
        if ausentes or desconhecidas:
            detalhes = []
            if ausentes:
                detalhes.append(f"ausentes={sorted(ausentes)}")
            if desconhecidas:
                detalhes.append(f"desconhecidas={sorted(desconhecidas)}")
            raise ErroConstrucaoEntrada("; ".join(detalhes))

        return pd.DataFrame(
            [{coluna: valores[coluna] for coluna in self.colunas}],
            columns=list(self.colunas),
        )
