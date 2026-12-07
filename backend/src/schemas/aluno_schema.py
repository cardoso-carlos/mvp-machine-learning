"""Schema tipado e restritivo para entrada de uma predição."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.ml.preprocessador import FEATURE_COLUMNS


class AlunoInput(BaseModel):
    """Campos permitidos pelo modelo, sem identificador ou variável alvo."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    IDADE: int = Field(ge=16, le=100)
    SEXO: str = Field(min_length=1, max_length=32)
    ESTADO_CIVIL: str = Field(min_length=1, max_length=64)
    CIDADE: str = Field(min_length=1, max_length=128)
    CURSO: str = Field(min_length=1, max_length=512)
    MODALIDADE_ENSINO: str = Field(min_length=1, max_length=64)
    PERIODO_CURSO: str = Field(min_length=1, max_length=64)
    TIPO_INGRESSO: str = Field(min_length=1, max_length=128)
    BENEFICIO_FINANCEIRO: str = Field(min_length=1, max_length=64)
    BENEFICIO_FINANCEIRO_PERCENTUAL: float = Field(ge=0, le=100)
    DIA_VENCIMENTO_ESCOLHIDO: int = Field(ge=1, le=31)
    TRABALHA_ATUALMENTE: int = Field(ge=0, le=1)
    RESIDENCIA_PROPRIA_SIM_NAO: int = Field(ge=0, le=1)
    POSSUI_DEPENDENTES: int = Field(ge=0, le=1)
    RENDA_FAMILIAR: float = Field(gt=0, le=1_000_000)
    VALOR_PARCELA_PREVISTA: float = Field(gt=0, le=1_000_000)
    VALOR_PARCELA_PREVISTA_COM_DESCONTO: float = Field(gt=0, le=1_000_000)
    COMPROMETIMENTO_RENDA: float = Field(ge=0, le=200)

    @model_validator(mode="after")
    def validar_parcela_com_desconto(self) -> "AlunoInput":
        if self.VALOR_PARCELA_PREVISTA_COM_DESCONTO > self.VALOR_PARCELA_PREVISTA:
            raise ValueError(
                "VALOR_PARCELA_PREVISTA_COM_DESCONTO não pode superar "
                "VALOR_PARCELA_PREVISTA"
            )
        return self

    def para_features(self) -> dict[str, Any]:
        """Retorna somente as features, na ordem do contrato do modelo."""

        dados = self.model_dump()
        return {coluna: dados[coluna] for coluna in FEATURE_COLUMNS}
