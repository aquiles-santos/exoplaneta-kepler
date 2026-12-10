"""Engine e sessão do SQLite local."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.models import Base


def build_session_factory(database_url: str):
    options: dict = {}

    if database_url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}

        if database_url in {"sqlite://", "sqlite:///:memory:"}:
            options["poolclass"] = StaticPool

    engine = create_engine(database_url, **options)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
