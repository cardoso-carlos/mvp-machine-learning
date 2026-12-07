"""Contratos estáveis usados pelas camadas do back-end."""

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

import pandas as pd


class ModeloPreditivo(Protocol):
    """Contrato mínimo do Pipeline embarcado."""

    def predict(self, features: pd.DataFrame) -> Sequence[Any]:
        """Retorna uma classe para cada linha recebida."""


class RepositorioModelo(Protocol):
    """Abstrai a origem do modelo para permitir testes com dublês."""

    def carregar(self) -> ModeloPreditivo:
        """Carrega um modelo aprovado."""


class ConstrutorEntrada(Protocol):
    """Converte um mapeamento validado em DataFrame do modelo."""

    def construir(self, valores: Mapping[str, Any]) -> pd.DataFrame:
        """Constrói uma linha com as colunas na ordem do contrato."""
