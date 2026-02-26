from pydantic import BaseModel


class DashboardResponse(BaseModel):
    kpis: dict
    by_category: list[dict]
    by_vendor: list[dict]
    monthly_trend: list[dict]
    vendors_accordion_summary: list[dict]
