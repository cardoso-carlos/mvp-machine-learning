"""Carregamento controlado do único modelo aprovado do back-end."""

from dataclasses import dataclass
from pathlib import Path
from typing import cast

import joblib

from src.domain.interfaces import ModeloPreditivo, RepositorioModelo


class ErroPersistenciaModelo(RuntimeError):
    """Erro ao localizar ou validar o artefato embarcado."""


@dataclass(frozen=True)
class RepositorioJoblibAprovado(RepositorioModelo):
    """Lê somente o arquivo com nome esperado no diretório configurado."""

    diretorio_modelo: Path
    nome_esperado: str = "pipeline_pagador.pkl"

    def carregar(self) -> ModeloPreditivo:
        caminho = self.diretorio_modelo / self.nome_esperado
        if caminho.is_symlink() or not caminho.is_file():
            raise ErroPersistenciaModelo(
                f"Modelo aprovado não encontrado: {caminho}"
            )

        try:
            modelo = joblib.load(caminho)
        except Exception as exc:  # noqa: BLE001 - converte erro de infraestrutura
            raise ErroPersistenciaModelo(
                "Não foi possível carregar o modelo aprovado"
            ) from exc

        if not callable(getattr(modelo, "predict", None)):
            raise ErroPersistenciaModelo(
                "O artefato não implementa a operação predict"
            )
        return cast(ModeloPreditivo, modelo)
