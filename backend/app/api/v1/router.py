from fastapi import APIRouter
from app.api.v1.endpoints import appointments, catalogs, reports

api_router = APIRouter(prefix="/api")
api_router.include_router(catalogs.router)
api_router.include_router(appointments.router)
api_router.include_router(reports.router)