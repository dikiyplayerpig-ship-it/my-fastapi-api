# Задача 2: создай здесь хранилище в памяти
#
# Нужно:
# - словарь todos
# - счётчик next_id
# - функции: add_todo, get_all_todos, get_todo, update_todo, delete_todo, clear_todos
# Словарь, где ключ - ID (int), а значение - данные задачи (dict).




todos: dict[int, dict] = {}
next_id: int = 1

def add_todo(title: str, description: str | None = None) -> dict:
    global next_id
    todo = {
        "id": next_id,
        "title": title,
        "description": description,
        "completed": False
    }
    todos[next_id] = todo
    next_id += 1
    return todo

def get_all_todos() -> list[dict]:
    return list(todos.values())

def get_todo(todo_id: int) -> dict | None:
    return todos.get(todo_id)

def update_todo(todo_id: int, title: str | None = None, 
                description: str | None = None, 
                completed: bool | None = None) -> dict | None:
    if todo_id not in todos:
        return None
    
    # Обновляем только если значение не None:
    if title is not None:
        todos[todo_id]["title"] = title
    if description is not None:
        todos[todo_id]["description"] = description
    if completed is not None:
        todos[todo_id]["completed"] = completed
        
    return todos[todo_id]

def delete_todo(todo_id: int) -> bool:
    if todo_id in todos:
        del todos[todo_id]
        return True
    return False

def clear_todos() -> None:
    """Сброс состояния хранилища для корректной работы тестов."""
    global next_id
    todos.clear()
    next_id = 1