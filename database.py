from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from settings import required_setting

engine = create_engine(required_setting("DATABASE_URL"), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    with SessionLocal() as db:
        yield db
