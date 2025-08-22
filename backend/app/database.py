from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from tenacity import retry, wait_fixed, stop_after_attempt
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://creditintel:creditintel@db:5432/creditintel"
)


# Retry connection if Postgres isn't ready yet
@retry(wait=wait_fixed(2), stop=stop_after_attempt(10))
def get_engine():
    return create_engine(DATABASE_URL)

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
