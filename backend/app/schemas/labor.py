from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator


class LaborEmployeeCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    cost_per_day: Decimal | None = None
    cost_per_hour: Decimal | None = None


class LaborEmployeePatchRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    cost_per_day: Decimal | None = None
    cost_per_hour: Decimal | None = None


class LaborEmployeeOut(BaseModel):
    id: str
    company_id: str
    full_name: str
    cost_per_day: Decimal | None
    cost_per_hour: Decimal | None
    created_at: datetime


class LaborTimesheetCreateRequest(BaseModel):
    project_id: str
    employee_id: str
    work_date: date
    days_worked: Decimal | None = None
    hours_worked: Decimal | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_workload(self) -> "LaborTimesheetCreateRequest":
        if self.days_worked is None and self.hours_worked is None:
            raise ValueError("days_worked or hours_worked is required")
        return self


class LaborTimesheetPatchRequest(BaseModel):
    project_id: str | None = None
    employee_id: str | None = None
    work_date: date | None = None
    days_worked: Decimal | None = None
    hours_worked: Decimal | None = None
    notes: str | None = None


class LaborTimesheetOut(BaseModel):
    id: str
    company_id: str
    project_id: str
    employee_id: str
    work_date: date
    days_worked: Decimal | None
    hours_worked: Decimal | None
    cost_amount: Decimal
    notes: str | None
    created_at: datetime
