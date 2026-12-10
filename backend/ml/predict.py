"""Predição de uma linha com os nomes das onze colunas."""

import pandas as pd

from backend.ml.features import FEATURE_NAMES, LABELS_PT


def predict_features(
    pipeline,
    values: dict[str, float],
) -> tuple[str, dict[str, float] | None]:
    frame = pd.DataFrame([values], columns=list(FEATURE_NAMES))
    raw_label = str(pipeline.predict(frame)[0])

    if raw_label not in LABELS_PT:
        raise RuntimeError("O modelo devolveu uma classe desconhecida.")

    label = LABELS_PT[raw_label]

    if not _supports_probability(pipeline):
        return label, None

    scores = pipeline.predict_proba(frame)[0]
    classes = [str(item) for item in pipeline.classes_]
    probabilities = {
        LABELS_PT[name]: float(score)
        for name, score in zip(classes, scores, strict=True)
    }
    return label, probabilities


def _supports_probability(pipeline) -> bool:
    estimator = pipeline.steps[-1][1]

    if not callable(getattr(estimator, "predict_proba", None)):
        return False

    return getattr(estimator, "probability", True) is not False
