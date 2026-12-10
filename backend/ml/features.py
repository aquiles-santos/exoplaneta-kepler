"""Onze atributos, faixas e rótulos usados pelo pipeline e pela API."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureSpec:
    name: str
    label: str
    unit: str
    minimum: float
    maximum: float

    @property
    def description(self) -> str:
        low = _format_number(self.minimum)
        high = _format_number(self.maximum)

        if self.unit == "adimensional":
            subject = f"{self.label} ({self.unit})"
        else:
            subject = f"{self.label}, em {self.unit}"

        return f"{subject}. Mínimo {low} e máximo {high}."


def _format_number(value: float) -> str:
    text = format(value, "f").rstrip("0").rstrip(".")

    if text in {"", "-"}:
        text = "0"

    return text.replace(".", ",")


FEATURES: tuple[FeatureSpec, ...] = (
    FeatureSpec("koi_period", "Período orbital", "dias", 0.241842544, 1071.232624),
    FeatureSpec("koi_duration", "Duração do trânsito", "horas", 0.1046, 138.54),
    FeatureSpec("koi_depth", "Profundidade do trânsito", "ppm", 0.8, 921671),
    FeatureSpec("koi_prad", "Raio do planeta", "raios terrestres", 0.08, 928.96),
    FeatureSpec("koi_teq", "Temperatura de equilíbrio", "K", 92, 4529),
    FeatureSpec("koi_insol", "Insolação", "fluxo terrestre", 0.02, 99175.88),
    FeatureSpec(
        "koi_model_snr",
        "Relação sinal-ruído do trânsito",
        "adimensional",
        0,
        9054.7,
    ),
    FeatureSpec("koi_impact", "Parâmetro de impacto", "adimensional", 0, 1.993),
    FeatureSpec("koi_steff", "Temperatura efetiva da estrela", "K", 2661, 11357),
    FeatureSpec(
        "koi_slogg",
        "Gravidade superficial da estrela",
        "log10 (cm/s²)",
        0.452,
        5.283,
    ),
    FeatureSpec("koi_srad", "Raio da estrela", "raios solares", 0.116, 98.38),
)

FEATURE_NAMES: tuple[str, ...] = tuple(feature.name for feature in FEATURES)
FEATURE_BY_NAME: dict[str, FeatureSpec] = {
    feature.name: feature for feature in FEATURES
}

CLASS_LABELS: tuple[str, ...] = ("CONFIRMED", "FALSE POSITIVE")
LABELS_PT: dict[str, str] = {
    "CONFIRMED": "planeta confirmado",
    "FALSE POSITIVE": "falso positivo",
}
