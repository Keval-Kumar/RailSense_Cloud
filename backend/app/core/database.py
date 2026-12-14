"""Database engine and session management with PostgreSQL + SQLite fallback."""
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

Base = declarative_base()


def _create_engine_with_fallback():
    db_url = settings.DATABASE_URL
    connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {}
    try:
        eng = create_engine(db_url, connect_args=connect_args, pool_pre_ping=True)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Connected to primary database: %s", db_url.split("@")[-1])
        return eng, "postgresql" if "postgresql" in db_url else "sqlite"
    except Exception as exc:
        logger.warning("Primary DB unavailable (%s). Falling back to local SQLite.", exc)
        fallback_url = "sqlite:///./railsense_local.db"
        eng = create_engine(fallback_url, connect_args={"check_same_thread": False})
        return eng, "sqlite-fallback"


engine, DB_BACKEND_TYPE = _create_engine_with_fallback()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency yielding a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
