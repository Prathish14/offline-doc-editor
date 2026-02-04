from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from backend.models import init_db
from backend.routes import documents, templates
from fastapi.responses import RedirectResponse
import uvicorn

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"

@asynccontextmanager
async def lifespan(app: FastAPI):
    (BASE_DIR / "storage").mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "storage" / "documents").mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "storage" / "templates").mkdir(parents=True, exist_ok=True)
    await init_db()
    yield

app = FastAPI(title="Smart Office", description="Offline document editor", lifespan=lifespan)
app.include_router(documents.router, prefix="/documents", tags=["documents"])
app.include_router(templates.router, prefix="/templates", tags=["templates"])

# Serve frontend
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
