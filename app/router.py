from fastapi import APIRouter, status
from app.schemas import TodoCreate, TodoResponse
from app.schemas import TodoUpdate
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




@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo_data: TodoUpdate):

    updated_todo = storage.update_todo(
        todo_id=todo_id,
        title=todo_data.title,
        description=todo_data.description,
        completed=todo_data.completed
    )
    
    if not updated_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
        

    return updated_todo






@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):

    success = storage.delete_todo(todo_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    return None