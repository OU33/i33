import csv
from datetime import date
from io import BytesIO, StringIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, require_any_role
from app.db.models import CompanyMember
from app.services.analytics import build_export_summary

router = APIRouter(prefix="/exports", tags=["exports"])

COLUMNS = ["Empresa", "Categoría", "Total sin IVA", "IVA", "Total con IVA"]


@router.get("/summary.csv")
async def export_csv(
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
):
    rows = await build_export_summary(db=db, company_id=member.company_id, date_from=date_from, date_to=date_to)
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return StreamingResponse(iter([buffer.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=summary.csv"})


@router.get("/summary.xlsx")
async def export_xlsx(
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    member: CompanyMember = Depends(require_any_role({"admin", "accountant", "viewer"})),
    db: AsyncSession = Depends(get_db_session),
):
    rows = await build_export_summary(db=db, company_id=member.company_id, date_from=date_from, date_to=date_to)
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(COLUMNS)
    for row in rows:
        ws.append([row[c] for c in COLUMNS])
    out = BytesIO()
    wb.save(out)
    out.seek(0)
    return StreamingResponse(out, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=summary.xlsx"})
