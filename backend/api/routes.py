"""Rotas de predição, histórico e saúde."""

from flask import current_app
from flask_openapi3 import APIBlueprint, Tag

from backend.errors import ModelUnavailable
from backend.schemas.prediction import (
    ErrorResponse,
    FeatureInput,
    HealthResponse,
    HistoryQuery,
    HistoryResponse,
    PredictResponse,
)
from backend.services.prediction import list_predictions, predict_case

api = APIBlueprint("api", __name__)

_PREDICTION = Tag(name="Predição", description="Classificação de um sinal de trânsito.")
_HISTORY = Tag(name="Histórico", description="Predições gravadas neste processo.")
_HEALTH = Tag(name="Saúde", description="Estado do modelo embarcado.")
_ERRORS = {
    422: ErrorResponse,
    500: ErrorResponse,
    503: ErrorResponse,
}


@api.post(
    "/predict",
    tags=[_PREDICTION],
    summary="Classificar um sinal de trânsito",
    description=(
        "Recebe as onze medidas e devolve a classe, a probabilidade quando o "
        "modelo oferece e a versão do arquivo carregado."
    ),
    responses={200: PredictResponse, **_ERRORS},
)
def predict(body: FeatureInput):
    model = _require_model()
    stored = predict_case(
        model,
        current_app.extensions["session_factory"],
        body.model_dump(),
    )
    return PredictResponse(
        prediction=stored.prediction,
        probabilities=stored.probabilities,
        model_version=stored.model_version,
    ).model_dump(by_alias=True)


@api.get(
    "/predictions",
    tags=[_HISTORY],
    summary="Listar predições gravadas",
    description="A lista vem da mais recente para a mais antiga.",
    responses={200: HistoryResponse, **_ERRORS},
)
def predictions(query: HistoryQuery):
    rows = list_predictions(current_app.extensions["session_factory"], query.limit)
    return HistoryResponse(
        items=[
            {
                "id": row.id,
                "created_at": row.created_at,
                "inputs": row.inputs,
                "prediction": row.prediction,
                "probabilities": row.probabilities,
                "model_version": row.model_version,
            }
            for row in rows
        ]
    ).model_dump(by_alias=True)


@api.get(
    "/health",
    tags=[_HEALTH],
    summary="Verificar o modelo carregado",
    responses={200: HealthResponse, **_ERRORS},
)
def health():
    model = _require_model()
    return HealthResponse(status="ok", model_version=model.version).model_dump()


def _require_model():
    model = current_app.extensions.get("classifier")

    if model is None:
        raise ModelUnavailable()

    return model
