from sqlalchemy import String, Boolean, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from app.database import Base

# наследуемся от Base, который создали в прошлом задании
class Todo(Base):
    __tablename__ = "todos"  # имя таблицы в базе данных

   
    # Mapped[...] говорит Python, какой тип данных там будет
    # mapped_column(...) задает настройки для базы данных
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # автоматическое время создания
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    

    
    # пвтоматическое время обновления при каждом изменении
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(), 
        onupdate=func.now()
    )