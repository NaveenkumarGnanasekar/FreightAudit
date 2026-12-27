import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///./freight.db"))
Session = sessionmaker(engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with Session() as s:
        yield s
