from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def check_and_update_schema():
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    if inspector.has_table("paper_metadata"):
        columns = [col["name"] for col in inspector.get_columns("paper_metadata")]
        with engine.connect() as conn:
            if "extracted_analysis" not in columns:
                try:
                    conn.execute(text("ALTER TABLE paper_metadata ADD COLUMN extracted_analysis TEXT"))
                    conn.commit()
                except Exception as e:
                    print(f"Error adding extracted_analysis column: {e}")
            if "comparison_results" not in columns:
                try:
                    conn.execute(text("ALTER TABLE paper_metadata ADD COLUMN comparison_results TEXT"))
                    conn.commit()
                except Exception as e:
                    print(f"Error adding comparison_results column: {e}")

# Run schema update check on import/initialization
try:
    check_and_update_schema()
except Exception as e:
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
