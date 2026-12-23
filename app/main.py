from fastapi import FastAPI

import app.models  # noqa: F401
from app.db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="VaultShare")


@app.get("/health")
def health():
    return {"status": "ok"}