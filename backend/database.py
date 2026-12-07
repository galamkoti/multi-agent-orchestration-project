
import logging
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from config.settings import settings


logger = logging.getLogger(__name__)


# PostgreSQL engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=settings.DEBUG
)


# Database session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """Provide a database session and always close it."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def test_db_connection() -> bool:
    """Check database connectivity without exposing credentials."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("PostgreSQL connection successful.")
        return True

    except SQLAlchemyError as error:
        logger.error(
            "PostgreSQL connection failed. Error type: %s",
            type(error).__name__
        )
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_db_connection()
