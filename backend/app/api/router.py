from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.categories import router as categories_router
from app.api.v1.companies import router as companies_router
from app.api.v1.dashboards import router as dashboards_router
from app.api.v1.documents import router as documents_router
from app.api.v1.exports import router as exports_router
from app.api.v1.health import router as health_router
from app.api.v1.invitations import router as invitations_router
from app.api.v1.invoices import router as invoices_router
from app.api.v1.labor import router as labor_router
from app.api.v1.projects import router as projects_router
from app.api.v1.vendors import router as vendors_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(companies_router)
api_router.include_router(invitations_router)
api_router.include_router(projects_router)
api_router.include_router(vendors_router)
api_router.include_router(categories_router)
api_router.include_router(documents_router)
api_router.include_router(invoices_router)
api_router.include_router(labor_router)
api_router.include_router(dashboards_router)
api_router.include_router(exports_router)
