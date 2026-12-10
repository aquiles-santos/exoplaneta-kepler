"""Carga do pipeline depois da conferência do manifesto."""

import hashlib
import hmac
import json
import pickle  # nosec B403
from dataclasses import dataclass
from pathlib import Path

import sklearn
from sklearn.pipeline import Pipeline

from backend.errors import ModelLoadError
from backend.ml.features import CLASS_LABELS, FEATURE_NAMES


@dataclass(frozen=True)
class LoadedModel:
    pipeline: Pipeline
    version: str


def load_verified_model(model_path: Path, manifest_path: Path) -> LoadedModel:
    if not model_path.is_file():
        raise ModelLoadError("O arquivo do modelo não existe.")

    if not manifest_path.is_file():
        raise ModelLoadError("O manifesto do modelo não existe.")

    manifest = _read_manifest(manifest_path)
    payload = model_path.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    declared_hash = manifest.get("sha256")

    if not _same_secret(digest, declared_hash):
        raise ModelLoadError("O hash do modelo não confere com o manifesto.")

    declared_version = manifest.get("sklearn_version")

    if not isinstance(declared_version, str) or declared_version == "":
        raise ModelLoadError("O manifesto não informa a versão do scikit-learn.")

    if not _same_secret(sklearn.__version__, declared_version):
        raise ModelLoadError(
            "A versão do scikit-learn do manifesto difere da instalada."
        )

    pipeline = _read_pipeline(payload)
    _require_pipeline(pipeline)
    return LoadedModel(pipeline=pipeline, version=digest)


def _read_manifest(path: Path) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ModelLoadError("O manifesto do modelo é inválido.") from exc

    if not isinstance(payload, dict):
        raise ModelLoadError("O manifesto do modelo é inválido.")
    return payload


def _read_pipeline(payload: bytes):
    try:
        # Hash do manifesto conferido acima. Sem isso o arquivo não chega aqui.
        return pickle.loads(payload)  # nosec B301
    except (
        pickle.UnpicklingError,
        AttributeError,
        EOFError,
        ImportError,
        IndexError,
        TypeError,
        ValueError,
        ModuleNotFoundError,
    ) as exc:
        raise ModelLoadError("O artefato não pôde ser lido.") from exc


def _require_pipeline(pipeline) -> None:
    if not isinstance(pipeline, Pipeline):
        raise ModelLoadError("O artefato não é um pipeline.")

    names = [str(name) for name in getattr(pipeline, "feature_names_in_", [])]

    if names != list(FEATURE_NAMES):
        raise ModelLoadError("O pipeline não tem as onze colunas esperadas.")

    labels = {str(label) for label in getattr(pipeline, "classes_", [])}

    if labels != set(CLASS_LABELS):
        raise ModelLoadError("O pipeline não tem as duas classes esperadas.")


def _same_secret(left: object, right: object) -> bool:
    if not isinstance(left, str) or not isinstance(right, str):
        return False

    left_bytes = left.encode()
    right_bytes = right.encode()

    if len(left_bytes) != len(right_bytes):
        return False

    return hmac.compare_digest(left_bytes, right_bytes)
