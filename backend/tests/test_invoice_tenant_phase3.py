import pytest


async def _register_login(client, email: str):
    await client.post(
        "/api/auth/register",
        json={"email": email, "full_name": email.split("@")[0], "password": "supersecret123"},
    )
    login = await client.post("/api/auth/login", json={"email": email, "password": "supersecret123"})
    return login.json()["access_token"]


@pytest.mark.asyncio
async def test_invoice_tenant_isolation(client):
    token_a = await _register_login(client, "a@example.com")
    token_b = await _register_login(client, "b@example.com")

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    comp_a = await client.post("/api/companies", json={"name": "Comp A"}, headers=headers_a)
    comp_b = await client.post("/api/companies", json={"name": "Comp B"}, headers=headers_b)
    company_a = comp_a.json()["id"]
    company_b = comp_b.json()["id"]

    project_a = await client.post(
        "/api/projects",
        json={"name": "Proyecto A", "code": "PA"},
        headers={**headers_a, "X-Company-Id": company_a},
    )
    vendor_a = await client.post(
        "/api/vendors",
        json={"name": "Proveedor A", "tax_id": "A123"},
        headers={**headers_a, "X-Company-Id": company_a},
    )

    invoice_a = await client.post(
        "/api/invoices",
        json={
            "project_id": project_a.json()["id"],
            "vendor_id": vendor_a.json()["id"],
            "invoice_number": "INV-A",
            "issue_date": "2024-01-01",
            "base_amount": "100.00",
            "vat_amount": "21.00",
            "total_amount": "121.00",
            "currency": "EUR",
            "notes": "x",
            "source": "manual",
        },
        headers={**headers_a, "X-Company-Id": company_a},
    )
    assert invoice_a.status_code == 201
    invoice_id = invoice_a.json()["id"]

    forbidden = await client.get(
        f"/api/invoices/{invoice_id}",
        headers={**headers_b, "X-Company-Id": company_b},
    )
    assert forbidden.status_code in (403, 404)
