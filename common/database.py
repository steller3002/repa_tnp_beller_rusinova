from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from common.settings import get_db_settings

connection_string = get_db_settings().connection_string
engine = create_engine(connection_string, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
