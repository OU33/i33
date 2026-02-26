import asyncio
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.db.models import (
    Category,
    Company,
    CompanyMember,
    Invoice,
    Document,
    LaborEmployee,
    LaborTimesheet,
    Project,
    User,
    Vendor,
)
from app.db.models.enums import RoleEnum
from app.db.session import SessionLocal


async def main() -> None:
    async with SessionLocal() as db:
        users = [
            User(email="admin@demo.com", full_name="Admin Demo", hashed_password=hash_password("supersecret123")),
            User(email="viewer@demo.com", full_name="Viewer Demo", hashed_password=hash_password("supersecret123")),
        ]
        db.add_all(users)
        await db.flush()

        companies = [Company(name="Demo Constructora A"), Company(name="Demo Constructora B")]
        db.add_all(companies)
        await db.flush()

        db.add_all(
            [
                CompanyMember(company_id=companies[0].id, user_id=users[0].id, role=RoleEnum.admin.value),
                CompanyMember(company_id=companies[0].id, user_id=users[1].id, role=RoleEnum.viewer.value),
                CompanyMember(company_id=companies[1].id, user_id=users[0].id, role=RoleEnum.accountant.value),
                CompanyMember(company_id=companies[1].id, user_id=users[1].id, role=RoleEnum.viewer.value),
            ]
        )

        for comp in companies:
            categories = [
                Category(company_id=comp.id, name="Materiales"),
                Category(company_id=comp.id, name="Transporte"),
                Category(company_id=comp.id, name="Mano de obra"),
            ]
            db.add_all(categories)
            await db.flush()

            projects = [Project(company_id=comp.id, name=f"Obra {comp.name[-1]}-1", code="OB1", is_active=True), Project(company_id=comp.id, name=f"Obra {comp.name[-1]}-2", code="OB2", is_active=True)]
            vendors = [Vendor(company_id=comp.id, name=f"Proveedor {i} {comp.name[-1]}", tax_id=f"TAX{i}{comp.name[-1]}") for i in range(1, 4)]
            db.add_all(projects + vendors)
            await db.flush()

            employee = LaborEmployee(company_id=comp.id, full_name=f"Empleado {comp.name[-1]}", cost_per_day=Decimal("120.00"), cost_per_hour=Decimal("18.00"))
            db.add(employee)
            await db.flush()

            for i in range(10):
                base = Decimal("100.00") + Decimal(i)
                iva = (base * Decimal("0.21")).quantize(Decimal("0.01"))
                inv = Invoice(
                    company_id=comp.id,
                    project_id=projects[i % 2].id,
                    vendor_id=vendors[i % 3].id,
                    category_id=categories[i % 2].id,
                    invoice_number=f"INV-{comp.name[-1]}-{i}",
                    issue_date=date.today() - timedelta(days=i),
                    base_amount=base,
                    vat_amount=iva,
                    total_amount=base + iva,
                    currency="EUR",
                    source="manual",
                    status="draft",
                )
                db.add(inv)

            db.add_all([
                Document(company_id=comp.id, uploaded_by_user_id=users[0].id, file_name="dup_a.pdf", content_type="application/pdf", s3_key=f"{comp.id}/dup_a.pdf", sha256="dup-sha-seed", size_bytes=100),
                Document(company_id=comp.id, uploaded_by_user_id=users[0].id, file_name="dup_b.pdf", content_type="application/pdf", s3_key=f"{comp.id}/dup_b.pdf", sha256="dup-sha-seed", size_bytes=120),
            ])

            for i in range(5):
                db.add(
                    LaborTimesheet(
                        company_id=comp.id,
                        project_id=projects[i % 2].id,
                        employee_id=employee.id,
                        work_date=date.today() - timedelta(days=i),
                        days_worked=Decimal("1.00"),
                        hours_worked=None,
                        cost_amount=Decimal("120.00"),
                        notes="Seed timesheet",
                    )
                )

        await db.commit()
        count = await db.execute(select(Company))
        print(f"Seed completado para {len(count.scalars().all())} empresas")


if __name__ == "__main__":
    asyncio.run(main())
