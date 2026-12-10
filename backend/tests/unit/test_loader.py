import hashlib
import json
import pickle

import pandas as pd
import pytest
import sklearn

from backend.app import create_app
from backend.errors import ModelLoadError
from backend.ml.features import FEATURE_NAMES, FEATURES
from backend.ml.loader import load_verified_model
from backend.tests.support import (
    ROOT,
    bound_input,
    fit_tree,
    write_artifact,
    write_manifest,
)

EXPORTED_SHA256 = "09a9202aba5dc991fd0e585a4b3de67cc2d16a947751d8f3f008323d558387c4"


def test_loader_accepts_a_pipeline_whose_hash_matches_the_manifest(tmp_path):
    model_path = write_artifact(tmp_path, fit_tree())
    manifest_path = write_manifest(tmp_path, model_path)

    loaded = load_verified_model(model_path, manifest_path)

    assert loaded.version == hashlib.sha256(model_path.read_bytes()).hexdigest()


def test_loader_rejects_a_changed_byte_before_reading_the_artifact(tmp_path):
    model_path = write_artifact(tmp_path, payload=b"not-a-pickle")
    manifest_path = write_manifest(tmp_path, model_path, sha256="0" * 64)

    with pytest.raises(ModelLoadError, match="não confere"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_bytes_that_match_the_hash_but_are_not_a_pipeline(tmp_path):
    model_path = write_artifact(tmp_path, payload=b"not-a-pickle")
    manifest_path = write_manifest(tmp_path, model_path)

    with pytest.raises(ModelLoadError, match="não pôde ser lido"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_a_missing_manifest(tmp_path):
    model_path = write_artifact(tmp_path, fit_tree())

    with pytest.raises(ModelLoadError, match="manifesto do modelo não existe"):
        load_verified_model(model_path, tmp_path / "model.manifest.json")


def test_loader_rejects_a_missing_model_file(tmp_path):
    model_path = tmp_path / "model.pkl"
    manifest_path = tmp_path / "model.manifest.json"
    manifest_path.write_text("{}", encoding="utf-8")

    with pytest.raises(ModelLoadError, match="arquivo do modelo não existe"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_an_invalid_manifest(tmp_path):
    model_path = write_artifact(tmp_path, fit_tree())
    manifest_path = tmp_path / "model.manifest.json"
    manifest_path.write_text("{", encoding="utf-8")

    with pytest.raises(ModelLoadError, match="inválido"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_a_different_sklearn_version_before_unpickling(tmp_path):
    model_path = write_artifact(tmp_path, payload=b"not-a-pickle")
    manifest_path = write_manifest(tmp_path, model_path, sklearn_version="9.9.9")

    with pytest.raises(ModelLoadError, match="difere da instalada"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_an_empty_sklearn_version(tmp_path):
    model_path = write_artifact(tmp_path, fit_tree())
    manifest_path = write_manifest(tmp_path, model_path, sklearn_version="")

    with pytest.raises(ModelLoadError, match="não informa a versão"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_an_object_that_is_not_a_pipeline(tmp_path):
    model_path = write_artifact(tmp_path, payload=pickle_dict())
    manifest_path = write_manifest(tmp_path, model_path)

    with pytest.raises(ModelLoadError, match="não é um pipeline"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_a_pipeline_without_the_eleven_column_names(tmp_path):
    rows = [
        [feature.minimum for feature in FEATURES],
        [feature.maximum for feature in FEATURES],
    ]
    columns = [f"col_{index}" for index in range(len(FEATURES))]
    frame = pd.DataFrame(rows, columns=columns)
    pipeline = fit_tree()
    pipeline.fit(frame, ["CONFIRMED", "FALSE POSITIVE"])
    model_path = write_artifact(tmp_path, pipeline)
    manifest_path = write_manifest(tmp_path, model_path)

    with pytest.raises(ModelLoadError, match="onze colunas"):
        load_verified_model(model_path, manifest_path)


def test_loader_rejects_a_pipeline_with_other_classes(tmp_path):
    pipeline = fit_tree()
    frame = pd.DataFrame(
        [bound_input("min"), bound_input("max")],
        columns=list(FEATURE_NAMES),
    )
    pipeline.fit(frame, ["A", "B"])
    model_path = write_artifact(tmp_path, pipeline)
    manifest_path = write_manifest(tmp_path, model_path)

    with pytest.raises(ModelLoadError, match="duas classes"):
        load_verified_model(model_path, manifest_path)


def test_loader_reads_the_exported_artifact():
    loaded = load_verified_model(
        ROOT / "backend/artifacts/model.pkl",
        ROOT / "backend/artifacts/model.manifest.json",
    )

    assert loaded.version == EXPORTED_SHA256
    assert sklearn.__version__ == "1.6.1"


def test_create_app_logs_the_reason_and_does_not_start(tmp_path, caplog):
    model_path = write_artifact(tmp_path, payload=b"not-a-pickle")
    manifest_path = write_manifest(tmp_path, model_path, sha256="f" * 64)
    caplog.set_level("INFO")

    with pytest.raises(ModelLoadError, match="não confere"):
        create_app(
            model_path=model_path,
            manifest_path=manifest_path,
            database_url="sqlite://",
        )

    reasons = [
        json.loads(record.message)["reason"]
        for record in caplog.records
        if record.message.startswith("{")
    ]
    assert any("não confere" in reason for reason in reasons)


def pickle_dict() -> bytes:
    return pickle.dumps({"kind": "not-a-pipeline"})
