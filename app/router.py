from fastapi import APIRouter, status
from app.schemas import TodoCreate, TodoResponse
from app import storage

router = APIRouter(prefix="/todos", tags=["todos"])

# Задача 4: Создание новой задачи
@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo_data: TodoCreate):
    new_todo = storage.add_todo(
        title=todo_data.title, 
        description=todo_data.description
    )
    return new_todo

@router.get("", response_model=list[TodoResponse])
def get_todos():
    # Получаем список словарей из нашего хранилища
    all_todos = storage.get_all_todos()
    return all_todos