import hashlib

import pandas as pd
import pytest
from sklearn.metrics import f1_score

from backend.ml.features import CLASS_LABELS, FEATURE_NAMES
from backend.ml.loader import load_verified_model
from backend.tests.support import ROOT

# F1 macro e F1 confirmado: média da validação no treino menos um desvio.
MINIMUM_SCORES = {
    "f1_macro": 0.884,
    "f1_confirmed": 0.863,
}

MODEL_PATH = ROOT / "backend" / "artifacts" / "model.pkl"
MANIFEST_PATH = ROOT / "backend" / "artifacts" / "model.manifest.json"
GOLDEN_PATH = ROOT / "data" / "golden" / "kepler-exoplanet-golden.csv"
LABEL_COLUMN = "koi_disposition"


def test_deployed_artifact_loads_only_when_the_manifest_hash_matches():
    loaded = load_verified_model(MODEL_PATH, MANIFEST_PATH)
    digest = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()

    assert loaded.version == digest


def test_golden_dataset_keeps_the_eleven_features_and_the_label():
    frame = pd.read_csv(GOLDEN_PATH)

    assert list(frame.columns) == [*FEATURE_NAMES, LABEL_COLUMN]


def test_golden_dataset_accepts_only_confirmed_and_false_positive():
    frame = pd.read_csv(GOLDEN_PATH)
    labels = set(frame[LABEL_COLUMN].astype(str))

    assert labels == set(CLASS_LABELS)
    assert not frame.isna().any().any()


@pytest.fixture(scope="module")
def golden_scores():
    frame = pd.read_csv(GOLDEN_PATH)
    expected = [*FEATURE_NAMES, LABEL_COLUMN]

    if list(frame.columns) != expected:
        pytest.fail("O golden dataset precisa ter as onze colunas e a disposição.")

    labels = frame[LABEL_COLUMN].astype(str)

    if set(labels) != set(CLASS_LABELS):
        pytest.fail("O golden dataset só aceita CONFIRMED e FALSE POSITIVE.")

    if frame.isna().any().any():
        pytest.fail("O golden dataset não pode ter valor ausente.")

    loaded = load_verified_model(MODEL_PATH, MANIFEST_PATH)
    predicted = loaded.pipeline.predict(frame.loc[:, list(FEATURE_NAMES)])
    measured = {
        "f1_macro": float(f1_score(labels, predicted, average="macro")),
        "f1_confirmed": float(f1_score(labels, predicted, pos_label="CONFIRMED")),
    }
    return measured


@pytest.mark.parametrize("metric", list(MINIMUM_SCORES))
def test_golden_dataset_meets_the_minimum(golden_scores, metric):
    measured = golden_scores[metric]
    minimum = MINIMUM_SCORES[metric]
    message = f"{metric}: medido {measured:.6f}, mínimo {minimum:.3f}"
    print(message)

    assert measured >= minimum, message
