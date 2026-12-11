import json

import pytest

from backend.app import create_app
from backend.ml.loader import LoadedModel
from backend.tests.support import (
    MODEL_VERSION,
    ROOT,
    bound_input,
    fit_tree,
    sample_input,
)

EXPORTED_SHA256 = "09a9202aba5dc991fd0e585a4b3de67cc2d16a947751d8f3f008323d558387c4"


@pytest.fixture
def client():
    model = LoadedModel(pipeline=fit_tree(), version=MODEL_VERSION)
    app = create_app(model=model, database_url="sqlite://")
    return app.test_client()


def test_health_returns_the_loaded_version(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "model_version": MODEL_VERSION}


def test_predict_returns_the_class_and_stores_the_row(client):
    response = client.post("/predict", json=bound_input("min"))

    assert response.status_code == 200
    body = response.get_json()
    assert body["prediction"] == "planeta confirmado"
    assert set(body["probabilities"]) == {"planeta confirmado", "falso positivo"}
    assert body["model_version"] == MODEL_VERSION

    history = client.get("/predictions").get_json()
    assert history["items"][0]["prediction"] == "planeta confirmado"
    assert history["items"][0]["model_version"] == MODEL_VERSION
    assert history["items"][0]["created_at"].endswith("Z")
    assert history["items"][0]["inputs"]["koi_period"] == pytest.approx(
        bound_input("min")["koi_period"]
    )


def test_the_same_input_returns_the_same_class(client):
    payload = sample_input()

    first = client.post("/predict", json=payload).get_json()["prediction"]
    second = client.post("/predict", json=payload).get_json()["prediction"]

    assert first == second


def test_history_is_newest_first_and_respects_limit(client):
    assert client.get("/predictions").get_json() == {"items": []}
    client.post("/predict", json=bound_input("max"))
    client.post("/predict", json=bound_input("min"))

    listed = client.get("/predictions").get_json()["items"]
    assert [item["prediction"] for item in listed] == [
        "planeta confirmado",
        "falso positivo",
    ]
    limited = client.get("/predictions?limit=1").get_json()["items"]
    assert len(limited) == 1
    assert limited[0]["prediction"] == "planeta confirmado"
    assert client.get("/predictions?limit=100").status_code == 200


@pytest.mark.parametrize("limit", ["0", "101", "-1", "abc", "1.5"])
def test_invalid_limit_returns_422(client, limit):
    response = client.get(f"/predictions?limit={limit}")

    assert response.status_code == 422
    body = response.get_json()["error"]
    assert body["code"] == "validation_error"
    assert body["field"] == "limit"
    assert "Traceback" not in response.get_data(as_text=True)


def test_extra_query_is_rejected(client):
    response = client.get("/predictions?limit=20&page=1")

    assert response.status_code == 422
    assert response.get_json()["error"]["field"] == "page"


@pytest.mark.parametrize(
    ("payload", "field", "fragment"),
    [
        (
            {
                key: value
                for key, value in sample_input().items()
                if key != "koi_period"
            },
            "koi_period",
            "é obrigatório",
        ),
        (
            sample_input() | {"koi_period": 0.1},
            "koi_period",
            "fora da faixa aceita",
        ),
        (
            sample_input() | {"koi_depth": "615.8"},
            "koi_depth",
            "precisa ser um número",
        ),
        (
            sample_input() | {"kepler_name": "K00752.01"},
            "kepler_name",
            "Campo não aceito.",
        ),
    ],
)
def test_invalid_predict_body_returns_422(client, payload, field, fragment):
    response = client.post("/predict", json=payload)

    assert response.status_code == 422
    body = response.get_json()["error"]
    assert body["code"] == "validation_error"
    assert body["field"] == field
    assert fragment in body["message"]
    assert "Traceback" not in response.get_data(as_text=True)


def test_invalid_json_returns_422_without_a_stack(client):
    response = client.post(
        "/predict",
        data=b"{",
        content_type="application/json",
    )

    assert response.status_code == 422
    body = response.get_json()["error"]
    assert body["code"] == "validation_error"
    assert "field" not in body
    assert "Traceback" not in response.get_data(as_text=True)


def test_unknown_route_returns_the_error_envelope(client):
    response = client.get("/ausente")

    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "not_found"
    assert "<html" not in response.get_data(as_text=True).lower()


def test_internal_error_hides_the_exception(client, monkeypatch):
    def explode(*_args, **_kwargs):
        raise RuntimeError("segredo-interno")

    monkeypatch.setattr("backend.api.routes.predict_case", explode)
    response = client.post("/predict", json=sample_input())
    text = response.get_data(as_text=True)

    assert response.status_code == 500
    assert response.get_json()["error"]["code"] == "internal_error"
    assert "segredo-interno" not in text
    assert "Traceback" not in text


def test_health_and_predict_report_a_missing_model():
    app = create_app(require_model=False, database_url="sqlite://")
    bare = app.test_client()

    health = bare.get("/health")
    predict = bare.post("/predict", json=sample_input())

    assert health.status_code == 503
    assert health.get_json()["error"]["code"] == "model_unavailable"
    assert predict.status_code == 503
    assert predict.get_json()["error"]["code"] == "model_unavailable"


def test_access_log_omits_the_measures_and_the_class(client, caplog):
    caplog.set_level("INFO")
    payload = sample_input()
    payload["koi_period"] = 321.654
    response = client.post("/predict", json=payload)
    client.post("/predict", json=sample_input() | {"koi_period": 99999})

    lines = [
        json.loads(record.message)
        for record in caplog.records
        if record.name == "kepler.access" and record.message.startswith("{")
    ]
    predict_lines = [line for line in lines if line["path"] == "/predict"]
    assert len(predict_lines) == 2
    success = predict_lines[0]
    assert success["method"] == "POST"
    assert success["status"] == 200
    assert success["model_version"] == MODEL_VERSION
    assert isinstance(success["request_id"], str) and success["request_id"]
    assert success["latency_ms"] >= 0
    raw = "\n".join(
        record.message for record in caplog.records if record.name == "kepler.access"
    )
    assert "321.654" not in raw
    assert "99999" not in raw
    assert response.get_json()["prediction"] not in raw


def test_cors_allows_only_the_configured_origin(client):
    allowed = client.get("/health", headers={"Origin": "http://127.0.0.1:5000"})
    denied = client.get("/health", headers={"Origin": "http://evil.example"})

    assert allowed.headers["Access-Control-Allow-Origin"] == "http://127.0.0.1:5000"
    assert denied.headers.get("Access-Control-Allow-Origin") != "http://evil.example"


def test_openapi_lists_the_three_routes(client):
    response = client.get("/openapi/openapi.json")

    assert response.status_code == 200
    spec = response.get_json()
    assert spec["info"]["version"] == "1.0.0"
    assert set(spec["paths"]) >= {"/predict", "/predictions", "/health"}
    predict = spec["paths"]["/predict"]["post"]
    schema_ref = predict["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    assert schema_ref.endswith("/FeatureInput")
    assert "koi_period" in spec["components"]["schemas"]["FeatureInput"]["properties"]
    assert "422" in predict["responses"]
    assert "200" in predict["responses"]


def test_frontend_files_are_served(client):
    page = client.get("/")
    styles = client.get("/styles.css")
    script = client.get("/scripts.js")

    assert page.status_code == 200
    assert page.mimetype == "text/html"
    assert b'id="prediction-form"' in page.data
    assert styles.status_code == 200
    assert styles.mimetype == "text/css"
    assert script.status_code == 200
    assert b"API_BASE_URL" in script.data


def test_exported_model_predicts_without_probabilities():
    app = create_app(
        model_path=ROOT / "backend/artifacts/model.pkl",
        manifest_path=ROOT / "backend/artifacts/model.manifest.json",
        database_url="sqlite://",
    )
    remote = app.test_client()

    first = remote.post("/predict", json=sample_input())
    second = remote.post("/predict", json=sample_input())

    assert first.status_code == 200
    body = first.get_json()
    assert body["probabilities"] is None
    assert body["model_version"] == EXPORTED_SHA256
    assert body["prediction"] in {"planeta confirmado", "falso positivo"}
    assert second.get_json()["prediction"] == body["prediction"]
    stored = remote.get("/predictions").get_json()["items"][0]
    assert stored["probabilities"] is None
    assert stored["prediction"] == body["prediction"]
    assert stored["model_version"] == EXPORTED_SHA256
