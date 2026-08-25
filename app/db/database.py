from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy_utils import create_database, database_exists

from app.core.config import Setting

setting = Setting()

DATABASE_URL = setting.DATABASE_URL

if not database_exists(DATABASE_URL):
    create_database(DATABASE_URL)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    db = SessionLocal()

    try: 
        yield db

    finally:
        db.close()

class Base(DeclarativeBase):
    pass
