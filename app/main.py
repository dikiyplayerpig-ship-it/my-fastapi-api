from fastapi import FastAPI
from app.router import router  # Импортируем роутер из задачи 4

app = FastAPI(title="TODO API")

# Задача 3: эндпоинт проверки работоспособности
@app.get("/health")
def health_check():
    return {"status": "ok"}

# Задача 4: Подключение основного роутера с логикой задач
app.include_router(router)