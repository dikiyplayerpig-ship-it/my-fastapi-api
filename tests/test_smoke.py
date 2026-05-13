import pytest

@pytest.mark.anyio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200

@pytest.mark.anyio
async def test_auth_works(auth_client):
    response = await auth_client.get("/todos")
    assert response.status_code == 200