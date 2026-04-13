"""
Тесты для проверки заданий.
Запускай по задачам: pytest -v -k "task1"
Или все сразу: pytest -v
"""

import pytest
from httpx import AsyncClient, ASGITransport
from pydantic import ValidationError


# ═══════════════════════════════════════════
# Задача 1 — Pydantic-схемы
# ═══════════════════════════════════════════

class TestTask1Schemas:
    """Проверяем, что схемы данных описаны правильно."""

    def test_task1_todo_create_valid(self):
        """TodoCreate принимает корректные данные."""
        from app.schemas import TodoCreate

        todo = TodoCreate(title="Купить молоко")
        assert todo.title == "Купить молоко"
        assert todo.description is None

    def test_task1_todo_create_with_description(self):
        """TodoCreate принимает title + description."""
        from app.schemas import TodoCreate

        todo = TodoCreate(title="Купить молоко", description="2 литра")
        assert todo.title == "Купить молоко"
        assert todo.description == "2 литра"

    def test_task1_todo_create_empty_title_rejected(self):
        """TodoCreate не принимает пустой title."""
        from app.schemas import TodoCreate

        with pytest.raises(ValidationError):
            TodoCreate(title="")

    def test_task1_todo_create_missing_title_rejected(self):
        """TodoCreate не принимает запрос без title."""
        from app.schemas import TodoCreate

        with pytest.raises(ValidationError):
            TodoCreate()

    def test_task1_todo_response_has_all_fields(self):
        """TodoResponse содержит id, title, description, completed."""
        from app.schemas import TodoResponse

        todo = TodoResponse(
            id=1,
            title="Тест",
            description=None,
            completed=False,
        )
        assert todo.id == 1
        assert todo.title == "Тест"
        assert todo.description is None
        assert todo.completed is False

    def test_task1_todo_update_all_optional(self):
        """TodoUpdate — все поля необязательные."""
        from app.schemas import TodoUpdate

        update = TodoUpdate()
        assert update.title is None
        assert update.description is None
        assert update.completed is None

    def test_task1_todo_update_partial(self):
        """TodoUpdate принимает только часть полей."""
        from app.schemas import TodoUpdate

        update = TodoUpdate(completed=True)
        assert update.completed is True
        assert update.title is None

    def test_task1_todo_update_empty_title_rejected(self):
        """TodoUpdate не принимает пустой title (если передан)."""
        from app.schemas import TodoUpdate

        with pytest.raises(ValidationError):
            TodoUpdate(title="")


# ═══════════════════════════════════════════
# Задача 2 — Хранилище в памяти
# ═══════════════════════════════════════════

class TestTask2Storage:
    """Проверяем, что хранилище работает корректно."""

    def setup_method(self):
        """Очищаем хранилище перед каждым тестом."""
        from app.storage import clear_todos
        clear_todos()

    def test_task2_add_todo(self):
        """add_todo создаёт задачу с правильными полями."""
        from app.storage import add_todo

        todo = add_todo("Купить молоко")
        assert todo["id"] == 1
        assert todo["title"] == "Купить молоко"
        assert todo["description"] is None
        assert todo["completed"] is False

    def test_task2_add_todo_with_description(self):
        """add_todo принимает description."""
        from app.storage import add_todo

        todo = add_todo("Купить молоко", description="2 литра")
        assert todo["description"] == "2 литра"

    def test_task2_add_increments_id(self):
        """Каждая новая задача получает уникальный id."""
        from app.storage import add_todo

        todo1 = add_todo("Первая")
        todo2 = add_todo("Вторая")
        assert todo1["id"] == 1
        assert todo2["id"] == 2

    def test_task2_get_all_todos(self):
        """get_all_todos возвращает все задачи."""
        from app.storage import add_todo, get_all_todos

        add_todo("Первая")
        add_todo("Вторая")
        todos = get_all_todos()
        assert len(todos) == 2

    def test_task2_get_todo_found(self):
        """get_todo возвращает задачу по id."""
        from app.storage import add_todo, get_todo

        add_todo("Тест")
        todo = get_todo(1)
        assert todo is not None
        assert todo["title"] == "Тест"

    def test_task2_get_todo_not_found(self):
        """get_todo возвращает None для несуществующего id."""
        from app.storage import get_todo

        assert get_todo(999) is None

    def test_task2_update_todo(self):
        """update_todo обновляет переданные поля."""
        from app.storage import add_todo, update_todo

        add_todo("Старый title")
        updated = update_todo(1, title="Новый title")
        assert updated is not None
        assert updated["title"] == "Новый title"

    def test_task2_update_todo_partial(self):
        """update_todo не трогает поля, которые не переданы."""
        from app.storage import add_todo, update_todo

        add_todo("Тест", description="Описание")
        updated = update_todo(1, completed=True)
        assert updated["title"] == "Тест"
        assert updated["description"] == "Описание"
        assert updated["completed"] is True

    def test_task2_update_todo_not_found(self):
        """update_todo возвращает None для несуществующего id."""
        from app.storage import update_todo

        assert update_todo(999, title="Нет") is None

    def test_task2_delete_todo(self):
        """delete_todo удаляет задачу и возвращает True."""
        from app.storage import add_todo, delete_todo, get_todo

        add_todo("Удали меня")
        assert delete_todo(1) is True
        assert get_todo(1) is None

    def test_task2_delete_todo_not_found(self):
        """delete_todo возвращает False для несуществующего id."""
        from app.storage import delete_todo

        assert delete_todo(999) is False

    def test_task2_clear_todos(self):
        """clear_todos очищает хранилище и сбрасывает счётчик."""
        from app.storage import add_todo, get_all_todos, clear_todos

        add_todo("Раз")
        add_todo("Два")
        clear_todos()
        assert get_all_todos() == []

        new_todo = add_todo("После очистки")
        assert new_todo["id"] == 1


# ═══════════════════════════════════════════
# Задача 3 — GET /health
# ═══════════════════════════════════════════

class TestTask3Health:
    """Проверяем эндпоинт /health."""

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task3_health_returns_ok(self, client):
        """GET /health возвращает {"status": "ok"}."""
        async with client as c:
            response = await c.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


# ═══════════════════════════════════════════
# Задача 4 — POST /todos
# ═══════════════════════════════════════════

class TestTask4CreateTodo:
    """Проверяем создание задачи."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task4_create_todo(self, client):
        """POST /todos создаёт задачу и возвращает 201."""
        async with client as c:
            response = await c.post("/todos", json={"title": "Новая задача"})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Новая задача"
        assert data["id"] == 1
        assert data["completed"] is False

    @pytest.mark.anyio
    async def test_task4_create_todo_with_description(self, client):
        """POST /todos принимает description."""
        async with client as c:
            response = await c.post(
                "/todos",
                json={"title": "Задача", "description": "Подробности"},
            )
        assert response.status_code == 201
        assert response.json()["description"] == "Подробности"

    @pytest.mark.anyio
    async def test_task4_create_todo_empty_title(self, client):
        """POST /todos с пустым title возвращает 422."""
        async with client as c:
            response = await c.post("/todos", json={"title": ""})
        assert response.status_code == 422

    @pytest.mark.anyio
    async def test_task4_create_todo_no_body(self, client):
        """POST /todos без тела возвращает 422."""
        async with client as c:
            response = await c.post("/todos")
        assert response.status_code == 422


# ═══════════════════════════════════════════
# Задача 5 — GET /todos (список)
# ═══════════════════════════════════════════

class TestTask5ListTodos:
    """Проверяем получение списка задач."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task5_list_empty(self, client):
        """GET /todos возвращает пустой список если задач нет."""
        async with client as c:
            response = await c.get("/todos")
        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.anyio
    async def test_task5_list_with_todos(self, client):
        """GET /todos возвращает все задачи."""
        async with client as c:
            await c.post("/todos", json={"title": "Первая"})
            await c.post("/todos", json={"title": "Вторая"})
            response = await c.get("/todos")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


# ═══════════════════════════════════════════
# Задача 6 — GET /todos/{todo_id}
# ═══════════════════════════════════════════

class TestTask6GetTodo:
    """Проверяем получение одной задачи."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task6_get_existing(self, client):
        """GET /todos/1 возвращает задачу."""
        async with client as c:
            await c.post("/todos", json={"title": "Тест"})
            response = await c.get("/todos/1")
        assert response.status_code == 200
        assert response.json()["title"] == "Тест"

    @pytest.mark.anyio
    async def test_task6_get_not_found(self, client):
        """GET /todos/999 возвращает 404."""
        async with client as c:
            response = await c.get("/todos/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Todo not found"


# ═══════════════════════════════════════════
# Задача 7 — PUT /todos/{todo_id}
# ═══════════════════════════════════════════

class TestTask7UpdateTodo:
    """Проверяем обновление задачи."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task7_update_title(self, client):
        """PUT /todos/1 обновляет title."""
        async with client as c:
            await c.post("/todos", json={"title": "Старый"})
            response = await c.put("/todos/1", json={"title": "Новый"})
        assert response.status_code == 200
        assert response.json()["title"] == "Новый"

    @pytest.mark.anyio
    async def test_task7_update_completed(self, client):
        """PUT /todos/1 обновляет completed."""
        async with client as c:
            await c.post("/todos", json={"title": "Задача"})
            response = await c.put("/todos/1", json={"completed": True})
        assert response.status_code == 200
        data = response.json()
        assert data["completed"] is True
        assert data["title"] == "Задача"  # title не изменился

    @pytest.mark.anyio
    async def test_task7_update_not_found(self, client):
        """PUT /todos/999 возвращает 404."""
        async with client as c:
            response = await c.put("/todos/999", json={"title": "Нет"})
        assert response.status_code == 404

    @pytest.mark.anyio
    async def test_task7_update_empty_title_rejected(self, client):
        """PUT /todos/1 с пустым title возвращает 422."""
        async with client as c:
            await c.post("/todos", json={"title": "Задача"})
            response = await c.put("/todos/1", json={"title": ""})
        assert response.status_code == 422


# ═══════════════════════════════════════════
# Задача 8 — DELETE /todos/{todo_id}
# ═══════════════════════════════════════════

class TestTask8DeleteTodo:
    """Проверяем удаление задачи."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task8_delete_existing(self, client):
        """DELETE /todos/1 удаляет задачу и возвращает 204."""
        async with client as c:
            await c.post("/todos", json={"title": "Удали меня"})
            response = await c.delete("/todos/1")
        assert response.status_code == 204

    @pytest.mark.anyio
    async def test_task8_delete_actually_removes(self, client):
        """После DELETE задача больше не доступна."""
        async with client as c:
            await c.post("/todos", json={"title": "Удали меня"})
            await c.delete("/todos/1")
            response = await c.get("/todos/1")
        assert response.status_code == 404

    @pytest.mark.anyio
    async def test_task8_delete_not_found(self, client):
        """DELETE /todos/999 возвращает 404."""
        async with client as c:
            response = await c.delete("/todos/999")
        assert response.status_code == 404


# ═══════════════════════════════════════════
# Задача 9 — Фильтрация и пагинация
# ═══════════════════════════════════════════

class TestTask9FilterPagination:
    """Проверяем фильтрацию и пагинацию."""

    @pytest.fixture(autouse=True)
    def clean_storage(self):
        from app.storage import clear_todos
        clear_todos()

    @pytest.fixture
    def client(self):
        from app.main import app
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.anyio
    async def test_task9_filter_completed(self, client):
        """GET /todos?completed=true возвращает только выполненные."""
        async with client as c:
            await c.post("/todos", json={"title": "Сделана"})
            await c.post("/todos", json={"title": "Не сделана"})
            await c.put("/todos/1", json={"completed": True})
            response = await c.get("/todos", params={"completed": True})
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Сделана"

    @pytest.mark.anyio
    async def test_task9_filter_not_completed(self, client):
        """GET /todos?completed=false возвращает только невыполненные."""
        async with client as c:
            await c.post("/todos", json={"title": "Сделана"})
            await c.post("/todos", json={"title": "Не сделана"})
            await c.put("/todos/1", json={"completed": True})
            response = await c.get("/todos", params={"completed": False})
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Не сделана"

    @pytest.mark.anyio
    async def test_task9_no_filter_returns_all(self, client):
        """GET /todos без фильтра возвращает все задачи."""
        async with client as c:
            await c.post("/todos", json={"title": "Раз"})
            await c.post("/todos", json={"title": "Два"})
            await c.post("/todos", json={"title": "Три"})
            response = await c.get("/todos")
        assert len(response.json()) == 3

    @pytest.mark.anyio
    async def test_task9_pagination_limit(self, client):
        """GET /todos?limit=2 возвращает максимум 2 задачи."""
        async with client as c:
            for i in range(5):
                await c.post("/todos", json={"title": f"Задача {i}"})
            response = await c.get("/todos", params={"limit": 2})
        assert len(response.json()) == 2

    @pytest.mark.anyio
    async def test_task9_pagination_skip(self, client):
        """GET /todos?skip=3 пропускает первые 3 задачи."""
        async with client as c:
            for i in range(5):
                await c.post("/todos", json={"title": f"Задача {i}"})
            response = await c.get("/todos", params={"skip": 3})
        assert len(response.json()) == 2

    @pytest.mark.anyio
    async def test_task9_pagination_skip_and_limit(self, client):
        """GET /todos?skip=1&limit=2 пропускает 1 и берёт 2."""
        async with client as c:
            for i in range(5):
                await c.post("/todos", json={"title": f"Задача {i}"})
            response = await c.get("/todos", params={"skip": 1, "limit": 2})
        data = response.json()
        assert len(data) == 2
        assert data[0]["title"] == "Задача 1"

    @pytest.mark.anyio
    async def test_task9_filter_and_paginate(self, client):
        """Фильтрация + пагинация работают вместе."""
        async with client as c:
            for i in range(6):
                await c.post("/todos", json={"title": f"Задача {i}"})
            # Отмечаем чётные как выполненные
            for i in [1, 3, 5]:
                await c.put(f"/todos/{i}", json={"completed": True})
            response = await c.get(
                "/todos",
                params={"completed": True, "skip": 1, "limit": 1},
            )
        data = response.json()
        assert len(data) == 1
