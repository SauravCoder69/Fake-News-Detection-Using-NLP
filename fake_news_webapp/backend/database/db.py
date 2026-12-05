from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import text
from backend.core.config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def ensure_sqlite_columns():
    if not DATABASE_URL.startswith("sqlite"):
        return
    with engine.begin() as connection:
        existing = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(analyses)")).fetchall()
        }
        additions = {
            "misleading_language": "TEXT",
            "ai_assessment": "VARCHAR(30)",
        }
        for name, column_type in additions.items():
            if name not in existing:
                connection.execute(
                    text(f"ALTER TABLE analyses ADD COLUMN {name} {column_type}")
                )

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
