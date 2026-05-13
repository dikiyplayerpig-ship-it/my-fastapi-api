import pytest

@pytest.mark.anyio
async def test_register_success(client):
    response = await client.post("/auth/register", json={"email": "new@user.com", "password": "password123"})
    assert response.status_code == 201

@pytest.mark.anyio
async def test_register_duplicate(client, test_user):
    response = await client.post("/auth/register", json={"email": "test@example.com", "password": "password123"})
    assert response.status_code == 409

@pytest.mark.anyio
async def test_login_success(client, test_user):
    response = await client.post("/auth/login", data={"username": "test@example.com", "password": "password123"})
    assert response.status_code == 200
    assert "access_token" in response.json()

@pytest.mark.anyio
async def test_login_fail(client, test_user):
    response = await client.post("/auth/login", data={"username": "test@example.com", "password": "wrong"})
    assert response.status_code == 401

@pytest.mark.anyio
async def test_todos_no_token(client):
    response = await client.get("/todos")
    assert response.status_code == 401

@pytest.mark.anyio
async def test_todos_bad_token(client):
    client.headers.update({"Authorization": "Bearer badtoken"})
    response = await client.get("/todos")
    assert response.status_code == 401