from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse
from app.auth import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # проверяем не занят ли email
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        # если занят — возвращаем ошибку 409 Conflict
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    
    # создаем пользователя
    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password) 
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user