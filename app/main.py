from fastapi import FastAPI
from app.api.routes import ingest

app = FastAPI()

app.include_router(ingest.router, prefix="/api", tags=["Ingest"])