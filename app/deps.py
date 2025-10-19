from app.database import SessionLocal

# Dependency for getting a DB session in FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
