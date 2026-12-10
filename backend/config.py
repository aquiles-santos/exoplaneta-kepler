"""Configuração por variável de ambiente, com padrão local."""

import os
from dataclasses import dataclass
from pathlib import Path


def _origins(raw: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in raw.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    model_path: Path
    manifest_path: Path
    database_url: str
    cors_origins: tuple[str, ...]

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")),
            model_path=Path(
                os.environ.get("MODEL_PATH", "backend/artifacts/model.pkl")
            ),
            manifest_path=Path(
                os.environ.get(
                    "MODEL_MANIFEST_PATH",
                    "backend/artifacts/model.manifest.json",
                )
            ),
            database_url=os.environ.get(
                "DATABASE_URL",
                "sqlite:///backend/predictions.db",
            ),
            cors_origins=_origins(
                os.environ.get("CORS_ORIGINS", "http://127.0.0.1:5000")
            ),
        )
