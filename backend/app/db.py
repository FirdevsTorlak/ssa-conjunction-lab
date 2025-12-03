import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_DSN = os.getenv("DB_DSN", "postgresql+psycopg2://ssa:ssa@db:5432/ssa_lab")

engine = create_engine(DB_DSN, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
