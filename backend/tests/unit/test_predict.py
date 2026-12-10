import pytest
from pydantic import ValidationError

from backend.ml.features import FEATURES
from backend.ml.predict import predict_features
from backend.schemas.errors import validation_payload
from backend.schemas.prediction import FeatureInput
from backend.tests.support import bound_input, fit_svm, fit_tree, sample_input


def test_tree_translates_confirmed_and_returns_probabilities():
    label, probabilities = predict_features(fit_tree(), bound_input("min"))

    assert label == "planeta confirmado"
    assert probabilities is not None
    assert set(probabilities) == {"planeta confirmado", "falso positivo"}
    assert sum(probabilities.values()) == pytest.approx(1)


def test_the_same_row_returns_the_same_class():
    pipeline = fit_tree()
    row = bound_input("max")

    first, _ = predict_features(pipeline, row)
    second, _ = predict_features(pipeline, row)

    assert first == second == "falso positivo"


def test_svm_without_probability_returns_a_null_distribution():
    pipeline = fit_svm()
    row = sample_input()

    first_label, first_probabilities = predict_features(pipeline, row)
    second_label, second_probabilities = predict_features(pipeline, row)

    assert first_probabilities is None
    assert second_probabilities is None
    assert first_label == second_label
    assert first_label in {"planeta confirmado", "falso positivo"}


def test_exact_bounds_are_accepted():
    FeatureInput.model_validate(bound_input("min"))
    FeatureInput.model_validate(bound_input("max"))


@pytest.mark.parametrize(
    ("field", "value", "fragment"),
    [
        ("koi_period", 0.1, "Período orbital fora da faixa aceita."),
        ("koi_period", "9.4", "Período orbital precisa ser um número."),
        (
            "koi_teq",
            float("nan"),
            "Temperatura de equilíbrio precisa ser um número finito.",
        ),
        ("koi_insol", float("inf"), "Insolação precisa ser um número finito."),
        ("koi_impact", True, "Parâmetro de impacto precisa ser um número."),
        ("koi_srad", None, "Raio da estrela precisa ser um número."),
    ],
)
def test_validation_message_names_the_field(field, value, fragment):
    payload = sample_input()
    payload[field] = value

    with pytest.raises(ValidationError) as caught:
        FeatureInput.model_validate(payload)

    body = validation_payload(caught.value)["error"]
    assert body["field"] == field
    assert body["message"] == fragment
    assert body["code"] == "validation_error"


def test_missing_field_is_required():
    payload = sample_input()
    payload.pop("koi_duration")

    with pytest.raises(ValidationError) as caught:
        FeatureInput.model_validate(payload)

    body = validation_payload(caught.value)["error"]
    assert body["field"] == "koi_duration"
    assert body["message"] == "Duração do trânsito é obrigatório."


def test_extra_field_is_rejected():
    payload = sample_input()
    payload["kepler_name"] = "Kepler-227 b"

    with pytest.raises(ValidationError) as caught:
        FeatureInput.model_validate(payload)

    body = validation_payload(caught.value)["error"]
    assert body["field"] == "kepler_name"
    assert body["message"] == "Campo não aceito."


def test_feature_table_has_the_eleven_columns():
    assert [feature.name for feature in FEATURES] == [
        "koi_period",
        "koi_duration",
        "koi_depth",
        "koi_prad",
        "koi_teq",
        "koi_insol",
        "koi_model_snr",
        "koi_impact",
        "koi_steff",
        "koi_slogg",
        "koi_srad",
    ]
