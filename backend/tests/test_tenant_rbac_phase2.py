import pytest


async def _register_login(client, email: str, name: str, password: str = "supersecret123") -> str:
    await client.post(
        "/api/auth/register",
        json={"email": email, "full_name": name, "password": password},
    )
    login = await client.post("/api/auth/login", json={"email": email, "password": password})
    return login.json()["access_token"]


@pytest.mark.asyncio
async def test_user_without_membership_cannot_use_foreign_company(client):
    owner_token = await _register_login(client, "owner@example.com", "Owner")
    owner_headers = {"Authorization": f"Bearer {owner_token}"}

    company_res = await client.post("/api/companies", json={"name": "Obra Uno"}, headers=owner_headers)
    assert company_res.status_code == 201
    company_id = company_res.json()["id"]

    other_token = await _register_login(client, "other@example.com", "Other")
    other_headers = {
        "Authorization": f"Bearer {other_token}",
        "X-Company-Id": company_id,
    }
    members_res = await client.get(f"/api/companies/{company_id}/members", headers=other_headers)
    assert members_res.status_code == 403


@pytest.mark.asyncio
async def test_viewer_cannot_create_invitation_but_admin_can(client):
    admin_token = await _register_login(client, "admin2@example.com", "Admin Two")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    company_res = await client.post("/api/companies", json={"name": "Obra Dos"}, headers=admin_headers)
    assert company_res.status_code == 201
    company_id = company_res.json()["id"]

    invite_res = await client.post(
        f"/api/companies/{company_id}/invitations",
        json={"invited_email": "viewer@example.com", "role": "viewer"},
        headers={**admin_headers, "X-Company-Id": company_id},
    )
    assert invite_res.status_code == 201
    invitation_token = invite_res.json()["token"]

    viewer_token = await _register_login(client, "viewer@example.com", "Viewer")
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}
    accept_res = await client.post("/api/invitations/accept", json={"token": invitation_token}, headers=viewer_headers)
    assert accept_res.status_code == 201

    viewer_invite_create = await client.post(
        f"/api/companies/{company_id}/invitations",
        json={"invited_email": "new@example.com", "role": "viewer"},
        headers={**viewer_headers, "X-Company-Id": company_id},
    )
    assert viewer_invite_create.status_code == 403

    admin_invite_create = await client.post(
        f"/api/companies/{company_id}/invitations",
        json={"invited_email": "accountant@example.com", "role": "accountant"},
        headers={**admin_headers, "X-Company-Id": company_id},
    )
    assert admin_invite_create.status_code == 201
