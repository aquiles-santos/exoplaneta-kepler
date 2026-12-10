"""Predição e leitura do histórico, sem conhecer HTTP."""

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select

from backend.db.models import PredictionRecord
from backend.ml.loader import LoadedModel
from backend.ml.predict import predict_features


@dataclass(frozen=True)
class StoredPrediction:
    id: int
    created_at: str
    inputs: dict
    prediction: str
    probabilities: dict | None
    model_version: str


def predict_case(model: LoadedModel, session_factory, values: dict) -> StoredPrediction:
    label, probabilities = predict_features(model.pipeline, values)
    created_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    session = session_factory()
    try:
        row = PredictionRecord(
            created_at=created_at,
            inputs=dict(values),
            prediction=label,
            probabilities=probabilities,
            model_version=model.version,
        )
        session.add(row)
        session.commit()
        return _view(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def list_predictions(session_factory, limit: int) -> list[StoredPrediction]:
    session = session_factory()
    try:
        rows = session.scalars(
            select(PredictionRecord)
            .order_by(PredictionRecord.created_at.desc(), PredictionRecord.id.desc())
            .limit(limit)
        ).all()
        return [_view(row) for row in rows]
    finally:
        session.close()


def _view(row: PredictionRecord) -> StoredPrediction:
    return StoredPrediction(
        id=row.id,
        created_at=row.created_at,
        inputs=dict(row.inputs),
        prediction=row.prediction,
        probabilities=None if row.probabilities is None else dict(row.probabilities),
        model_version=row.model_version,
    )
