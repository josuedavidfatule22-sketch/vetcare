from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import db
from app.utils.errors import handle_pg_error


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.open_pool()
    yield
    db.close_pool()


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/api/health", tags=["Health"])
def health_check():
    try:
        row = db.fetch_one("SELECT COUNT(*) AS total FROM vetcare.appointments;")
        return {"status": "ok", "appointments_count": row["total"]}
    except Exception as exc:
        raise handle_pg_error(exc)


# Servir el build de React en producción (Render) cuando exista vetcare/frontend/dist
FRONTEND_DIST = (Path(__file__).resolve().parents[2] / "frontend" / "dist").resolve()

if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Ruta API no encontrada.")
        file_path = (FRONTEND_DIST / full_path).resolve()
        if full_path and file_path.is_file() and file_path.is_relative_to(FRONTEND_DIST):
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")
