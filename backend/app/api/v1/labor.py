from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import CompanyMember, LaborEmployee, LaborTimesheet, Project
from app.schemas.labor import (
    LaborEmployeeCreateRequest,
    LaborEmployeeOut,
    LaborEmployeePatchRequest,
    LaborTimesheetCreateRequest,
    LaborTimesheetOut,
    LaborTimesheetPatchRequest,
)

router = APIRouter(prefix="/labor", tags=["labor"])


def _cost(employee: LaborEmployee, days: Decimal | None, hours: Decimal | None) -> Decimal:
    if days is not None and employee.cost_per_day is not None:
        return Decimal(str(days)) * Decimal(str(employee.cost_per_day))
    if hours is not None and employee.cost_per_hour is not None:
        return Decimal(str(hours)) * Decimal(str(employee.cost_per_hour))
    return Decimal("0")


@router.get("/employees", response_model=list[LaborEmployeeOut])
async def list_employees(member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})), db: AsyncSession = Depends(get_db_session)) -> list[LaborEmployeeOut]:
    res = await db.execute(select(LaborEmployee).where(LaborEmployee.company_id == member.company_id).order_by(LaborEmployee.created_at.desc()))
    return [LaborEmployeeOut.model_validate(x, from_attributes=True) for x in res.scalars().all()]


@router.post("/employees", response_model=LaborEmployeeOut, status_code=status.HTTP_201_CREATED)
async def create_employee(payload: LaborEmployeeCreateRequest, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> LaborEmployeeOut:
    row = LaborEmployee(company_id=member.company_id, **payload.model_dump())
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return LaborEmployeeOut.model_validate(row, from_attributes=True)


@router.patch("/employees/{employee_id}", response_model=LaborEmployeeOut)
async def patch_employee(employee_id: str, payload: LaborEmployeePatchRequest, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> LaborEmployeeOut:
    res = await db.execute(select(LaborEmployee).where(LaborEmployee.id == employee_id, LaborEmployee.company_id == member.company_id))
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Employee not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    await db.commit()
    await db.refresh(row)
    return LaborEmployeeOut.model_validate(row, from_attributes=True)


@router.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(employee_id: str, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> None:
    res = await db.execute(select(LaborEmployee).where(LaborEmployee.id == employee_id, LaborEmployee.company_id == member.company_id))
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Employee not found")
    await db.delete(row)
    await db.commit()


@router.get("/timesheets", response_model=list[LaborTimesheetOut])
async def list_timesheets(member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})), db: AsyncSession = Depends(get_db_session)) -> list[LaborTimesheetOut]:
    res = await db.execute(select(LaborTimesheet).where(LaborTimesheet.company_id == member.company_id).order_by(LaborTimesheet.work_date.desc()))
    return [LaborTimesheetOut.model_validate(x, from_attributes=True) for x in res.scalars().all()]


@router.post("/timesheets", response_model=LaborTimesheetOut, status_code=status.HTTP_201_CREATED)
async def create_timesheet(payload: LaborTimesheetCreateRequest, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> LaborTimesheetOut:
    project = await db.execute(select(Project).where(Project.id == payload.project_id, Project.company_id == member.company_id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="project_id invalid")
    emp_q = await db.execute(select(LaborEmployee).where(LaborEmployee.id == payload.employee_id, LaborEmployee.company_id == member.company_id))
    emp = emp_q.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=400, detail="employee_id invalid")
    cost = _cost(emp, payload.days_worked, payload.hours_worked)
    row = LaborTimesheet(company_id=member.company_id, cost_amount=cost, **payload.model_dump())
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return LaborTimesheetOut.model_validate(row, from_attributes=True)


@router.patch("/timesheets/{timesheet_id}", response_model=LaborTimesheetOut)
async def patch_timesheet(timesheet_id: str, payload: LaborTimesheetPatchRequest, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> LaborTimesheetOut:
    res = await db.execute(select(LaborTimesheet).where(LaborTimesheet.id == timesheet_id, LaborTimesheet.company_id == member.company_id))
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(row, k, v)
    emp = await db.execute(select(LaborEmployee).where(LaborEmployee.id == row.employee_id, LaborEmployee.company_id == member.company_id))
    emp_row = emp.scalar_one_or_none()
    if emp_row:
        row.cost_amount = _cost(emp_row, row.days_worked, row.hours_worked)
    await db.commit()
    await db.refresh(row)
    return LaborTimesheetOut.model_validate(row, from_attributes=True)


@router.delete("/timesheets/{timesheet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_timesheet(timesheet_id: str, member: CompanyMember = Depends(require_any_role({"admin", "accountant"})), db: AsyncSession = Depends(get_db_session)) -> None:
    res = await db.execute(select(LaborTimesheet).where(LaborTimesheet.id == timesheet_id, LaborTimesheet.company_id == member.company_id))
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    await db.delete(row)
    await db.commit()
