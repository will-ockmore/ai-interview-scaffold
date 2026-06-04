"""SQLAlchemy engine + session factory + ONE example model.

GOTCHA: only add persistence if the problem needs durable state. In-memory is
usually enough for an interview; a DB buys you setup cost and a new failure mode.
"""

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# GOTCHA: in-memory SQLite is per-connection. For a shared in-memory DB across
# sessions use "sqlite:///file::memory:?cache=shared&uri=true", or use a file.
engine = create_engine("sqlite:///app.db", echo=False)

# GOTCHA: expire_on_commit=True (default) detaches attrs after commit -> surprise
# lazy-load / DetachedInstanceError. Set False if you read objects post-commit.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class ExampleModel(Base):
    __tablename__ = "examples"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))


def init_db() -> None:
    # GOTCHA: create_all is fine for interviews; reach for Alembic only if asked.
    Base.metadata.create_all(engine)
