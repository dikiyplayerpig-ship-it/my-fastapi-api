from fastapi import FastAPI
from app.router import router # 
from app.auth_router import router as auth_router 
from app.config import settings

app = FastAPI(title="TODO API")

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Подключаем оба роутера
app.include_router(router)
app.include_router(auth_router)