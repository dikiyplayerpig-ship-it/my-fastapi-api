import pytest
from app.auth import create_access_token
from app.models import User
from app.auth import hash_password

@pytest.fixture
async def user_b(db):
    user = User(email="b@ex.com", hashed_password=hash_password("pass1234"))
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(data={"sub": str(user.id)})
    return {"user": user, "token": token}

@pytest.mark.anyio
async def test_isolation_list(auth_client, user_b, client):
    await auth_client.post("/todos", json={"title": "User A Task"})
    client.headers.update({"Authorization": f"Bearer {user_b['token']}"})
    response = await client.get("/todos")
    assert len(response.json()) == 0

@pytest.mark.anyio
async def test_isolation_get(auth_client, user_b, client):
    res = await auth_client.post("/todos", json={"title": "Secret A"})
    tid = res.json()["id"]
    client.headers.update({"Authorization": f"Bearer {user_b['token']}"})
    response = await client.get(f"/todos/{tid}")
    assert response.status_code == 404

@pytest.mark.anyio
async def test_isolation_update(auth_client, user_b, client):
    res = await auth_client.post("/todos", json={"title": "Task A"})
    tid = res.json()["id"]
    client.headers.update({"Authorization": f"Bearer {user_b['token']}"})
    response = await client.put(f"/todos/{tid}", json={"title": "Hacked"})
    assert response.status_code == 404

@pytest.mark.anyio
async def test_isolation_delete(auth_client, user_b, client):
    res = await auth_client.post("/todos", json={"title": "Task A"})
    tid = res.json()["id"]
    client.headers.update({"Authorization": f"Bearer {user_b['token']}"})
    response = await client.delete(f"/todos/{tid}")
    assert response.status_code == 404

@pytest.mark.anyio
async def test_same_titles_allowed(auth_client, user_b, client):
    await auth_client.post("/todos", json={"title": "Same"})
    client.headers.update({"Authorization": f"Bearer {user_b['token']}"})
    res = await client.post("/todos", json={"title": "Same"})
    assert res.status_code == 201