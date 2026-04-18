import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app



@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac



@pytest.mark.anyio
async def test_update_only_completed_status(client):
    """Проверяем, что можно обновить только статус, не меняя заголовок."""

    
    res = await client.post("/todos", json={"title": "Original Title"})
    todo_id = res.json()["id"]
    
    update_res = await client.put(f"/todos/{todo_id}", json={"completed": True})
        
    assert update_res.status_code == 200
    assert update_res.json()["completed"] is True
    assert update_res.json()["title"] == "Original Title"


@pytest.mark.anyio
async def test_delete_non_existent_todo(client):
    """Проверяем, что удаление несуществующей задачи возвращает 404."""
    
    response = await client.delete("/todos/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"




@pytest.mark.anyio
async def test_pagination_limit_works(client):
    """Создаем 3 задачи, запрашиваем 2."""
   
    for i in range(3):
        await client.post("/todos", json={"title": f"Task {i}"})
            
    response = await client.get("/todos", params={"limit": 2})
    
    data = response.json()
    assert len(data) == 2