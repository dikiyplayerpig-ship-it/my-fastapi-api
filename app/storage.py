from app.database import SessionLocal
from app.models import Todo

def clear_todos():
    db = SessionLocal()
    db.query(Todo).delete()
    db.commit()
    db.close()

def add_todo(title: str, description: str = None):
    db = SessionLocal()
    new_todo = Todo(title=title, description=description)
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    res = {"id": new_todo.id, "title": new_todo.title, "description": new_todo.description, "completed": new_todo.completed}
    db.close()
    return res

def get_all_todos():
    db = SessionLocal()
    todos = db.query(Todo).all()
    res = [{"id": t.id, "title": t.title, "description": t.description, "completed": t.completed} for t in todos]
    db.close()
    return res

def get_todo(todo_id: int):
    db = SessionLocal()
    t = db.query(Todo).filter(Todo.id == todo_id).first()
    res = {"id": t.id, "title": t.title, "description": t.description, "completed": t.completed} if t else None
    db.close()
    return res

def update_todo(todo_id: int, title: str = None, description: str = None, completed: bool = None):
    db = SessionLocal()
    t = db.query(Todo).filter(Todo.id == todo_id).first()
    if not t:
        db.close()
        return None
    if title is not None: t.title = title
    if description is not None: t.description = description
    if completed is not None: t.completed = completed
    db.commit()
    db.refresh(t)
    res = {"id": t.id, "title": t.title, "description": t.description, "completed": t.completed}
    db.close()
    return res

def delete_todo(todo_id: int):
    db = SessionLocal()
    t = db.query(Todo).filter(Todo.id == todo_id).first()
    if not t:
        db.close()
        return False
    db.delete(t)
    db.commit()
    db.close()
    return True