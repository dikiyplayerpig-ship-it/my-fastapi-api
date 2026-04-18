# Задача 1: создай здесь Pydantic-модели
# TodoCreate, TodoUpdate, TodoResponse
#
# Подсказка: from pydantic import BaseModel, Field
from pydantic import BaseModel, Field
from typing import Optional

class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool



    class Config:
        from_attributes = True