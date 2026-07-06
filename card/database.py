# ===========================================================
#  database.py  → FastAPI Payment Service Database Connector
# ===========================================================

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool

# -----------------------------------------------------------
# MySQL Database Configuration (Change username/password)
# -----------------------------------------------------------

DATABASE_URL = (
    "mysql+pymysql://root:password@localhost:3306/payment"
)

# -----------------------------------------------------------
# SQLAlchemy Engine (Production-ready)
# -----------------------------------------------------------
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_size=10,
    max_overflow=20,
    poolclass=QueuePool,
)

# -----------------------------------------------------------
# Session Maker (Used in FastAPI dependency injection)
# -----------------------------------------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# -----------------------------------------------------------
# Base Model (All SQLAlchemy models inherit this)
# -----------------------------------------------------------
Base = declarative_base()


# -----------------------------------------------------------
# Dependency: Get DB Session for FastAPI routes
# -----------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ===========================================================
# END OF FILE
# ===========================================================




SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"  # or MySQL/Postgres URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}  # only for SQLite
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()