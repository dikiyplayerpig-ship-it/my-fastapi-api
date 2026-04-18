from fastapi import APIRouter, status
from app.schemas import TodoCreate, TodoResponse
from app import storage
from fastapi import HTTPException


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
    all_todos = storage.get_all_todos()
    return all_todos


@router.get("/{todo_id}", response_model=TodoResponse)
def get_one_todo(todo_id: int):


    todo = storage.get_todo(todo_id)
    
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo