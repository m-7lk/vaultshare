from fastapi import FastAPI

import app.models  # noqa: F401
from app.db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="VaultShare")

from app.routes import status
app.include_router(status.router)
from app.routes import auth
app.include_router(auth.router)
@app.get("/health")
def health():
    return {"status": "ok"}