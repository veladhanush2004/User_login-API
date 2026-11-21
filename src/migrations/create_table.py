import logging

from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from src.repositories.schemas.schema import Base
from src.repositories.database import engine
from src.settings import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def check_connection() -> None:
    """Fail early with a clear message if the database is unreachable."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info(
            "connected to database '%s' at %s:%s",
            settings.db_name, settings.db_host, settings.db_port,
        )
    except OperationalError:
        logger.error(
            "cannot connect to database '%s' at %s:%s - check .env values and "
            "make sure the database exists",
            settings.db_name, settings.db_host, settings.db_port,
        )
        raise


def create_tables() -> None:
    """Create all tables defined in models.py. Existing tables are left untouched."""
    try:
        check_connection()
        Base.metadata.create_all(bind=engine)
        logger.info("tables ready: %s", inspect(engine).get_table_names())
    except SQLAlchemyError:
        logger.exception("failed to create tables")
        raise
    finally:
        engine.dispose()  # close pooled connections so the script exits cleanly


if __name__ == "__main__":
    create_tables()