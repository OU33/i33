import pytest


@pytest.mark.asyncio
async def test_register_login_refresh_flow(client):
    register_payload = {
        "email": "admin@example.com",
        "full_name": "Admin User",
        "password": "supersecret123",
    }
    register_res = await client.post("/api/auth/register", json=register_payload)
    assert register_res.status_code == 201
    assert register_res.json()["email"] == "admin@example.com"

    login_res = await client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "supersecret123"},
    )
    assert login_res.status_code == 200
    access_token = login_res.json()["access_token"]
    assert access_token

    me_res = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert me_res.status_code == 200
    assert me_res.json()["user"]["email"] == "admin@example.com"
    assert isinstance(me_res.json()["memberships"], list)

    refresh_res = await client.post("/api/auth/refresh", cookies=login_res.cookies)
    assert refresh_res.status_code == 200
    assert refresh_res.json()["access_token"]
