"""Apoio dos testes: pipeline mínimo e linhas dentro da faixa."""

import hashlib
import json
import pickle
from pathlib import Path

import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from backend.ml.features import CLASS_LABELS, FEATURE_NAMES, FEATURES

ROOT = Path(__file__).resolve().parents[2]
MODEL_VERSION = "ab" * 32


def sample_input() -> dict[str, float]:
    return {
        "koi_period": 9.48803557,
        "koi_duration": 2.9575,
        "koi_depth": 615.8,
        "koi_prad": 2.26,
        "koi_teq": 793.0,
        "koi_insol": 93.59,
        "koi_model_snr": 35.8,
        "koi_impact": 0.146,
        "koi_steff": 5455.0,
        "koi_slogg": 4.467,
        "koi_srad": 0.927,
    }


def bound_input(bound: str) -> dict[str, float]:
    return {
        feature.name: feature.minimum if bound == "min" else feature.maximum
        for feature in FEATURES
    }


def fit_tree() -> Pipeline:
    return _fit(DecisionTreeClassifier(random_state=0))


def fit_svm() -> Pipeline:
    return _fit(SVC(probability=False, random_state=0))


def write_artifact(
    directory: Path,
    pipeline=None,
    payload: bytes | None = None,
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    model_path = directory / "model.pkl"

    if payload is None:
        payload = pickle.dumps(pipeline)

    model_path.write_bytes(payload)
    return model_path


def write_manifest(directory: Path, model_path: Path, **overrides) -> Path:
    digest = hashlib.sha256(model_path.read_bytes()).hexdigest()
    body = {
        "sha256": digest,
        "sklearn_version": sklearn.__version__,
        "feature_names": list(FEATURE_NAMES),
        "class_labels": list(CLASS_LABELS),
        "cv_f1_macro": 0.1,
        "cv_f1_confirmed": 0.1,
    }
    body.update(overrides)
    manifest_path = directory / "model.manifest.json"
    manifest_path.write_text(json.dumps(body), encoding="utf-8")
    return manifest_path


def _fit(classifier) -> Pipeline:
    rows = [bound_input("min"), bound_input("max")]
    frame = pd.DataFrame(rows, columns=list(FEATURE_NAMES))
    pipeline = Pipeline(
        [
            ("scale", StandardScaler()),
            ("classifier", classifier),
        ]
    )
    pipeline.fit(frame, ["CONFIRMED", "FALSE POSITIVE"])
    return pipeline
