import pytest

@pytest.mark.anyio
async def test_update_only_status(auth_client):
    res = await auth_client.post("/todos", json={"title": "Original"})
    tid = res.json()["id"]
    update = await auth_client.put(f"/todos/{tid}", json={"completed": True})
    assert update.status_code == 200
    assert update.json()["completed"] is True
    assert update.json()["title"] == "Original"

@pytest.mark.anyio
async def test_delete_double(auth_client):
    res = await auth_client.post("/todos", json={"title": "X"})
    tid = res.json()["id"]
    await auth_client.delete(f"/todos/{tid}")
    response = await auth_client.delete(f"/todos/{tid}")
    assert response.status_code == 404

@pytest.mark.anyio
async def test_create_with_long_description(auth_client):
    response = await auth_client.post("/todos", json={"title": "T", "description": "D" * 500})
    assert response.status_code == 201