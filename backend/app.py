"""Aplicação Flask com o modelo embarcado."""

import json
import logging
import secrets
import sys
import time
from pathlib import Path

from flask import g, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException

from backend.api.routes import api
from backend.config import Settings
from backend.db.session import build_session_factory
from backend.errors import ModelLoadError, ModelUnavailable
from backend.ml.loader import LoadedModel, load_verified_model
from backend.schemas.errors import validation_payload
from backend.schemas.prediction import ErrorResponse

_FRONTEND_FILES = {
    "/": "index.html",
    "/styles.css": "styles.css",
    "/scripts.js": "scripts.js",
}


def create_app(
    *,
    model: LoadedModel | None = None,
    require_model: bool = True,
    model_path: Path | None = None,
    manifest_path: Path | None = None,
    database_url: str | None = None,
    cors_origins: tuple[str, ...] | None = None,
) -> OpenAPI:
    settings = Settings.from_env()
    _configure_logger("kepler.model")
    _configure_logger("kepler.access")

    if model is None and require_model:
        try:
            model = load_verified_model(
                settings.model_path if model_path is None else model_path,
                settings.manifest_path if manifest_path is None else manifest_path,
            )
        except ModelLoadError as exc:
            _log_model_failure(exc)
            raise

    session_factory = build_session_factory(
        settings.database_url if database_url is None else database_url
    )
    app = OpenAPI(
        "backend.app",
        info=Info(
            title="Classificador de exoplanetas do Kepler",
            version="1.0.0",
            description=(
                "Classifica um sinal de trânsito como planeta confirmado ou "
                "falso positivo."
            ),
        ),
        validation_error_status=422,
        validation_error_model=ErrorResponse,
        validation_error_callback=_validation_error,
    )
    app.config["PROPAGATE_EXCEPTIONS"] = False
    CORS(
        app,
        origins=list(settings.cors_origins if cors_origins is None else cors_origins),
    )
    app.extensions["classifier"] = model
    app.extensions["session_factory"] = session_factory
    app.register_api(api)
    _register_frontend(app)
    _register_errors(app)
    _register_access_log(app)
    return app


def main() -> None:
    settings = Settings.from_env()
    try:
        app = create_app()
    except ModelLoadError:
        sys.exit(1)

    app.run(host=settings.host, port=settings.port)


def _validation_error(error: ValidationError):
    response = jsonify(validation_payload(error))
    response.status_code = 422
    return response


def _register_errors(app: OpenAPI) -> None:
    @app.errorhandler(ModelUnavailable)
    def unavailable(_error: ModelUnavailable):
        return _error_response(
            "model_unavailable",
            "O modelo não está carregado.",
            503,
        )

    @app.errorhandler(HTTPException)
    def http_error(error: HTTPException):
        if error.response is not None:
            return error.response

        if error.code == 404:
            return _error_response("not_found", "Recurso não encontrado.", 404)

        return _error_response(
            "internal_error",
            "Erro interno ao processar a requisição.",
            error.code or 500,
        )

    @app.errorhandler(Exception)
    def unexpected(_error: Exception):
        logging.getLogger("kepler.model").exception("internal_error")
        return _error_response(
            "internal_error",
            "Erro interno ao processar a requisição.",
            500,
        )


def _register_access_log(app: OpenAPI) -> None:
    @app.before_request
    def start_request():
        g.started_at = time.perf_counter()
        g.request_id = secrets.token_hex(8)

    @app.after_request
    def write_access_log(response):
        started = getattr(g, "started_at", None)
        latency_ms = 0.0 if started is None else (time.perf_counter() - started) * 1000
        model = app.extensions.get("classifier")
        payload = {
            "request_id": getattr(g, "request_id", None),
            "method": request.method,
            "path": request.path,
            "status": response.status_code,
            "latency_ms": round(latency_ms, 3),
            "model_version": None if model is None else model.version,
        }
        logging.getLogger("kepler.access").info(json.dumps(payload, ensure_ascii=False))
        return response


def _register_frontend(app: OpenAPI) -> None:
    directory = Path(__file__).resolve().parent.parent / "frontend"

    def send_file(filename: str):
        return send_from_directory(str(directory), filename)

    for rule, filename in _FRONTEND_FILES.items():
        endpoint = f"frontend_{filename.replace('.', '_')}"
        app.add_url_rule(
            rule,
            endpoint,
            lambda filename=filename: send_file(filename),
        )


def _error_response(code: str, message: str, status: int):
    response = jsonify({"error": {"code": code, "message": message}})
    response.status_code = status
    return response


def _log_model_failure(error: ModelLoadError) -> None:
    logging.getLogger("kepler.model").error(
        json.dumps(
            {"event": "model_load_failed", "reason": str(error)},
            ensure_ascii=False,
        )
    )


def _configure_logger(name: str) -> None:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return

    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)


if __name__ == "__main__":
    main()
