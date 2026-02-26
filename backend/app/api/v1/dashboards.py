from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import CompanyMember
from app.schemas.dashboard import DashboardResponse
from app.services.analytics import build_dashboard

router = APIRouter(prefix="/dashboards", tags=["dashboards"])


@router.get("/company", response_model=DashboardResponse)
async def company_dashboard(member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})), db: AsyncSession = Depends(get_db_session)) -> DashboardResponse:
    data = await build_dashboard(db=db, company_id=member.company_id)
    return DashboardResponse.model_validate(data)


@router.get("/project/{project_id}", response_model=DashboardResponse)
async def project_dashboard(project_id: str, member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})), db: AsyncSession = Depends(get_db_session)) -> DashboardResponse:
    data = await build_dashboard(db=db, company_id=member.company_id, project_id=project_id)
    return DashboardResponse.model_validate(data)
