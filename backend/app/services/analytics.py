from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Category, Company, Invoice, LaborTimesheet, Vendor


def _d(value) -> Decimal:
    return Decimal(str(value or 0))


async def build_dashboard(db: AsyncSession, company_id: str, project_id: str | None = None) -> dict:
    invoice_where = [Invoice.company_id == company_id]
    labor_where = [LaborTimesheet.company_id == company_id]
    if project_id:
        invoice_where.append(Invoice.project_id == project_id)
        labor_where.append(LaborTimesheet.project_id == project_id)

    inv_totals = await db.execute(
        select(func.coalesce(func.sum(Invoice.base_amount), 0), func.coalesce(func.sum(Invoice.vat_amount), 0)).where(*invoice_where)
    )
    inv_base, inv_vat = inv_totals.one()

    labor_total_res = await db.execute(select(func.coalesce(func.sum(LaborTimesheet.cost_amount), 0)).where(*labor_where))
    labor_total = labor_total_res.scalar_one() or 0

    base_total = _d(inv_base) + _d(labor_total)
    vat_total = _d(inv_vat)
    grand_total = base_total + vat_total

    by_category_q = await db.execute(
        select(Category.name, func.coalesce(func.sum(Invoice.base_amount), 0), func.coalesce(func.sum(Invoice.vat_amount), 0))
        .join(Category, Category.id == Invoice.category_id, isouter=True)
        .where(*invoice_where)
        .group_by(Category.name)
    )
    by_category = [
        {
            "category": row[0] or "Sin categoría",
            "base_total": float(row[1]),
            "vat_total": float(row[2]),
            "grand_total": float(_d(row[1]) + _d(row[2])),
        }
        for row in by_category_q.all()
    ]
    by_category.append(
        {
            "category": "Mano de obra",
            "base_total": float(_d(labor_total)),
            "vat_total": 0.0,
            "grand_total": float(_d(labor_total)),
        }
    )

    by_vendor_q = await db.execute(
        select(Vendor.id, Vendor.name, func.coalesce(func.sum(Invoice.base_amount), 0), func.coalesce(func.sum(Invoice.vat_amount), 0), func.count(Invoice.id))
        .join(Vendor, Vendor.id == Invoice.vendor_id)
        .where(*invoice_where)
        .group_by(Vendor.id, Vendor.name)
        .order_by(func.sum(Invoice.base_amount).desc())
        .limit(10)
    )
    by_vendor = [
        {"vendor_id": r[0], "vendor": r[1], "base_total": float(r[2]), "vat_total": float(r[3]), "invoice_count": int(r[4])}
        for r in by_vendor_q.all()
    ]

    monthly_rows = await db.execute(select(Invoice.issue_date, Invoice.base_amount, Invoice.vat_amount).where(*invoice_where))
    monthly_map: dict[str, Decimal] = {}
    for issue_date, base, vat in monthly_rows.all():
        key = issue_date.strftime("%Y-%m")
        monthly_map[key] = monthly_map.get(key, Decimal("0")) + _d(base) + _d(vat)
    monthly = [{"month": k, "total": float(v)} for k, v in sorted(monthly_map.items())]

    vendors_accordion = []
    for v in by_vendor:
        inv_rows = await db.execute(
            select(Invoice.id, Invoice.invoice_number, Invoice.total_amount)
            .where(*invoice_where, Invoice.vendor_id == v["vendor_id"])
            .order_by(Invoice.issue_date.desc())
            .limit(10)
        )
        invoices = [{"id": r[0], "invoice_number": r[1], "total_amount": float(r[2])} for r in inv_rows.all()]
        vendors_accordion.append(
            {
                "vendor": v["vendor"],
                "base_total": v["base_total"],
                "vat_total": v["vat_total"],
                "invoice_count": v["invoice_count"],
                "invoices": invoices,
            }
        )

    return {
        "kpis": {"base_total": float(base_total), "vat_total": float(vat_total), "grand_total": float(grand_total)},
        "by_category": by_category,
        "by_vendor": by_vendor,
        "monthly_trend": monthly,
        "vendors_accordion_summary": vendors_accordion,
    }


async def build_export_summary(db: AsyncSession, company_id: str, date_from: date | None = None, date_to: date | None = None) -> list[dict]:
    where = [Invoice.company_id == company_id]
    company_name_q = await db.execute(select(Company.name).where(Company.id == company_id))
    company_name = company_name_q.scalar_one_or_none() or company_id

    if date_from:
        where.append(Invoice.issue_date >= date_from)
    if date_to:
        where.append(Invoice.issue_date <= date_to)

    inv_q = await db.execute(
        select(Category.name, func.coalesce(func.sum(Invoice.base_amount), 0), func.coalesce(func.sum(Invoice.vat_amount), 0))
        .join(Category, Category.id == Invoice.category_id, isouter=True)
        .where(*where)
        .group_by(Category.name)
    )

    data = []
    for category_name, base, vat in inv_q.all():
        base_d = _d(base)
        vat_d = _d(vat)
        data.append(
            {
                "Empresa": company_name,
                "Categoría": category_name or "Sin categoría",
                "Total sin IVA": float(base_d),
                "IVA": float(vat_d),
                "Total con IVA": float(base_d + vat_d),
            }
        )

    labor_where = [LaborTimesheet.company_id == company_id]
    if date_from:
        labor_where.append(LaborTimesheet.work_date >= date_from)
    if date_to:
        labor_where.append(LaborTimesheet.work_date <= date_to)
    labor_q = await db.execute(select(func.coalesce(func.sum(LaborTimesheet.cost_amount), 0)).where(*labor_where))
    labor = _d(labor_q.scalar_one() or 0)
    if labor > 0:
        data.append(
            {
                "Empresa": company_name,
                "Categoría": "Mano de obra",
                "Total sin IVA": float(labor),
                "IVA": 0.0,
                "Total con IVA": float(labor),
            }
        )

    return data
