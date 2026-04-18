from fastapi import APIRouter, status
from app.schemas import TodoCreate, TodoResponse
from app.schemas import TodoUpdate
from app import storage
from fastapi import HTTPException
from typing import Optional

router = APIRouter(prefix="/todos", tags=["todos"])

# Задача 4: Создание новой задачи
@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo_data: TodoCreate):
    new_todo = storage.add_todo(
        title=todo_data.title, 
        description=todo_data.description
    )
    return new_todo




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



@router.get("", response_model=list[TodoResponse])
def get_todos(
    completed: Optional[bool] = None, 
    skip: int = 0,                    
    limit: int = 10                   
):

    todos_list = storage.get_all_todos()
    

    if completed is not None:
        todos_list = [t for t in todos_list if t["completed"] == completed]
    
    return todos_list[skip : skip + limit]