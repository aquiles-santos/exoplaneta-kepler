"""Mensagens de validação em português, um campo por resposta."""

from pydantic import ValidationError

from backend.ml.features import FEATURE_BY_NAME

_RANGE_TYPES = {
    "greater_than_equal",
    "less_than_equal",
    "greater_than",
    "less_than",
}


def validation_payload(error: ValidationError) -> dict:
    detail = error.errors()[0]
    field = _field_name(detail.get("loc", ()))
    message = _message(field, str(detail.get("type", "")))
    body = {"code": "validation_error", "message": message}

    if field is not None:
        body["field"] = field

    return {"error": body}


def _field_name(loc: tuple) -> str | None:
    names = [item for item in loc if isinstance(item, str)]

    if not names:
        return None

    return names[-1]


def _message(field: str | None, error_type: str) -> str:
    if field is None:
        return "O corpo da requisição precisa ser um objeto JSON."

    if error_type == "extra_forbidden":
        return "Campo não aceito."

    if field == "limit":
        if error_type in _RANGE_TYPES:
            return "Limite fora da faixa aceita."

        return "Limite precisa ser um inteiro positivo."

    spec = FEATURE_BY_NAME.get(field)
    label = spec.label if spec is not None else field

    if error_type in _RANGE_TYPES:
        return f"{label} fora da faixa aceita."

    if error_type == "missing":
        return f"{label} é obrigatório."

    if error_type == "finite_number":
        return f"{label} precisa ser um número finito."

    return f"{label} precisa ser um número."
