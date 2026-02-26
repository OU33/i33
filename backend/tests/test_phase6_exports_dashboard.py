from datetime import date
from decimal import Decimal

import pytest


async def _register_login(client, email: str):
    await client.post("/api/auth/register", json={"email": email, "full_name": email.split("@")[0], "password": "supersecret123"})
    login = await client.post("/api/auth/login", json={"email": email, "password": "supersecret123"})
    return login.json()["access_token"]


@pytest.mark.asyncio
async def test_export_columns_and_dashboard_labor(client):
    token = await _register_login(client, "admin_export@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    comp = await client.post("/api/companies", json={"name": "Comp Export"}, headers=headers)
    company_id = comp.json()["id"]
    h = {**headers, "X-Company-Id": company_id}

    project = await client.post("/api/projects", json={"name": "Obra E", "code": "OE"}, headers=h)
    vendor = await client.post("/api/vendors", json={"name": "Prov E", "tax_id": "T1"}, headers=h)
    categories = await client.get("/api/categories", headers=h)
    category_id = categories.json()[0]["id"]

    await client.post(
        "/api/invoices",
        json={
            "project_id": project.json()["id"],
            "vendor_id": vendor.json()["id"],
            "category_id": category_id,
            "invoice_number": "INV-E-1",
            "issue_date": date.today().isoformat(),
            "base_amount": "100.00",
            "vat_amount": "21.00",
            "total_amount": "121.00",
            "currency": "EUR",
            "source": "manual",
        },
        headers=h,
    )

    employee = await client.post("/api/labor/employees", json={"full_name": "Emp E", "cost_per_day": "120.00"}, headers=h)
    await client.post(
        "/api/labor/timesheets",
        json={
            "project_id": project.json()["id"],
            "employee_id": employee.json()["id"],
            "work_date": date.today().isoformat(),
            "days_worked": "1.00",
        },
        headers=h,
    )

    csv_res = await client.get("/api/exports/summary.csv", headers=h)
    assert csv_res.status_code == 200
    lines = csv_res.text.splitlines()
    assert lines[0] == "Empresa,Categoría,Total sin IVA,IVA,Total con IVA"

    xlsx_res = await client.get("/api/exports/summary.xlsx", headers=h)
    assert xlsx_res.status_code == 200
    assert xlsx_res.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument")

    dash = await client.get("/api/dashboards/company", headers=h)
    assert dash.status_code == 200
    by_category = dash.json()["by_category"]
    assert any(item["category"] == "Mano de obra" for item in by_category)


@pytest.mark.asyncio
async def test_viewer_cannot_create_timesheet(client):
    admin_token = await _register_login(client, "admin_labor@example.com")
    viewer_token = await _register_login(client, "viewer_labor@example.com")

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

    comp = await client.post("/api/companies", json={"name": "Comp Labor RBAC"}, headers=admin_headers)
    company_id = comp.json()["id"]

    invite = await client.post(
        f"/api/companies/{company_id}/invitations",
        json={"invited_email": "viewer_labor@example.com", "role": "viewer"},
        headers={**admin_headers, "X-Company-Id": company_id},
    )
    await client.post("/api/invitations/accept", json={"token": invite.json()["token"]}, headers=viewer_headers)

    project = await client.post("/api/projects", json={"name": "Obra R", "code": "OR"}, headers={**admin_headers, "X-Company-Id": company_id})
    employee = await client.post("/api/labor/employees", json={"full_name": "Emp R", "cost_per_day": "100.00"}, headers={**admin_headers, "X-Company-Id": company_id})

    res = await client.post(
        "/api/labor/timesheets",
        json={
            "project_id": project.json()["id"],
            "employee_id": employee.json()["id"],
            "work_date": date.today().isoformat(),
            "days_worked": "1.00",
        },
        headers={**viewer_headers, "X-Company-Id": company_id},
    )
    assert res.status_code == 403
