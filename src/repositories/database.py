from collections.abc import Generator
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker, Session
from src.settings import settings

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username = settings.db_username,
    password = settings.db_password,
    host = settings.db_host,
    port = settings.db_port,
    database = settings.db_name)

engine = create_engine(
    database_url,
    pool_pre_ping = True
)

SessionLocal = sessionmaker(
    expire_on_commit = False,
    autoflush = False,
    bind = engine
)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()