# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    POSTGRES_USER = os.getenv("POSTGRES_USER", "posting")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "posting")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "posting_db")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5431")

    DATABASE_URL = (f"postgresql+asyncpg://"
                    f"{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
                    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
                    f"{POSTGRES_DB}")

config = Config()
