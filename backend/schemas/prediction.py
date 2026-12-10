"""Schemas de entrada e saída da API."""

import math
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from pydantic_core import PydanticCustomError

from backend.ml.features import FEATURES


def _finite_number(value: object) -> object:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PydanticCustomError("float_type", "precisa ser um número")

    if isinstance(value, float) and not math.isfinite(value):
        raise PydanticCustomError("finite_number", "precisa ser um número finito")

    return value


FiniteNumber = Annotated[float, BeforeValidator(_finite_number)]


def _feature_field(name: str):
    spec = next(feature for feature in FEATURES if feature.name == name)
    return Field(..., ge=spec.minimum, le=spec.maximum, description=spec.description)


class FeatureInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    koi_period: FiniteNumber = _feature_field("koi_period")
    koi_duration: FiniteNumber = _feature_field("koi_duration")
    koi_depth: FiniteNumber = _feature_field("koi_depth")
    koi_prad: FiniteNumber = _feature_field("koi_prad")
    koi_teq: FiniteNumber = _feature_field("koi_teq")
    koi_insol: FiniteNumber = _feature_field("koi_insol")
    koi_model_snr: FiniteNumber = _feature_field("koi_model_snr")
    koi_impact: FiniteNumber = _feature_field("koi_impact")
    koi_steff: FiniteNumber = _feature_field("koi_steff")
    koi_slogg: FiniteNumber = _feature_field("koi_slogg")
    koi_srad: FiniteNumber = _feature_field("koi_srad")


class ClassProbabilities(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    confirmed: float = Field(alias="planeta confirmado", ge=0, le=1)
    false_positive: float = Field(alias="falso positivo", ge=0, le=1)


class PredictResponse(BaseModel):
    prediction: Literal["planeta confirmado", "falso positivo"]
    probabilities: ClassProbabilities | None = Field(
        description="Nulo quando o modelo não oferece probabilidade."
    )
    model_version: str = Field(
        min_length=64,
        max_length=64,
        description="SHA-256 do arquivo do modelo.",
    )


class HistoryQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Quantidade de predições, da mais recente para a mais antiga.",
    )


class HistoryItem(BaseModel):
    id: int
    created_at: str = Field(description="Instante UTC no formato ISO-8601.")
    inputs: FeatureInput
    prediction: Literal["planeta confirmado", "falso positivo"]
    probabilities: ClassProbabilities | None
    model_version: str = Field(min_length=64, max_length=64)


class HistoryResponse(BaseModel):
    items: list[HistoryItem]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_version: str = Field(min_length=64, max_length=64)


class ErrorDetail(BaseModel):
    code: str
    message: str
    field: str | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail
