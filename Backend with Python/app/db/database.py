from sqlmodel import create_engine, SQLModel, Session
from app.core.settings import get_settings

engine = create_engine(get_settings().database_url, echo=False)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    return Session(engine)
