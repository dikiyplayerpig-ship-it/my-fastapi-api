import pytest
from pydantic import ValidationError
from datetime import datetime

class TestTask1Schemas:
    def test_task1_todo_create_valid(self):
        from app.schemas import TodoCreate
        todo = TodoCreate(title="Test")
        assert todo.title == "Test"

    def test_task1_todo_create_empty_title_rejected(self):
        from app.schemas import TodoCreate
        with pytest.raises(ValidationError):
            TodoCreate(title="")

    def test_task1_todo_response_has_all_fields(self):
        from app.schemas import TodoResponse
        todo = TodoResponse(id=1, title="X", description=None, completed=False, created_at=datetime.now(), updated_at=datetime.now())
        assert todo.id == 1

class TestTask3Health:
    @pytest.mark.anyio
    async def test_task3_health_returns_ok(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

class TestTaskTodosAPI:
    @pytest.mark.anyio
    async def test_task4_create_todo(self, auth_client):
        response = await auth_client.post("/todos", json={"title": "New"})
        assert response.status_code == 201
        assert response.json()["title"] == "New"

    @pytest.mark.anyio
    async def test_task4_create_todo_invalid(self, auth_client):
        response = await auth_client.post("/todos", json={"title": ""})
        assert response.status_code == 422

    @pytest.mark.anyio
    async def test_task5_list_todos(self, auth_client):
        await auth_client.post("/todos", json={"title": "T1"})
        response = await auth_client.get("/todos")
        assert response.status_code == 200
        assert len(response.json()) >= 1

    @pytest.mark.anyio
    async def test_task6_get_existing(self, auth_client):
        res = await auth_client.post("/todos", json={"title": "Find"})
        tid = res.json()["id"]
        response = await auth_client.get(f"/todos/{tid}")
        assert response.status_code == 200

    @pytest.mark.anyio
    async def test_task6_get_not_found(self, auth_client):
        response = await auth_client.get("/todos/9999")
        assert response.status_code == 404

    @pytest.mark.anyio
    async def test_task7_update_todo(self, auth_client):
        res = await auth_client.post("/todos", json={"title": "Old"})
        tid = res.json()["id"]
        response = await auth_client.put(f"/todos/{tid}", json={"title": "New"})
        assert response.json()["title"] == "New"

    @pytest.mark.anyio
    async def test_task8_delete_todo(self, auth_client):
        res = await auth_client.post("/todos", json={"title": "Del"})
        tid = res.json()["id"]
        assert (await auth_client.delete(f"/todos/{tid}")).status_code == 204
        assert (await auth_client.get(f"/todos/{tid}")).status_code == 404

    @pytest.mark.anyio
    async def test_task9_pagination(self, auth_client):
        for i in range(3):
            await auth_client.post("/todos", json={"title": f"T{i}"})
        response = await auth_client.get("/todos", params={"limit": 2})
        assert len(response.json()) == 2