from fastapi import FastAPI
from .db import Base, engine
from .models import Company

app = FastAPI(title="Credit Intelligence Backend")

# Create tables
Base.metadata.create_all(bind=engine)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Backend is live"}
