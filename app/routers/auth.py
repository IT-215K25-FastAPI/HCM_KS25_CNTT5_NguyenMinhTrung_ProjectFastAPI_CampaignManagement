from fastapi import APIRouter, Depends, status
from fastapi.requests import Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.services.auth import create_account, login
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.schemas.user import UserResponse
from app.core.response import ResponseSchema
from app.db.database import get_db

router = APIRouter(tags=['auth'])

@router.post("/auth/register", response_model=ResponseSchema[UserResponse], status_code=status.HTTP_201_CREATED)
def register_account(rq: Request, data: RegisterRequest, db: Session = Depends(get_db)):
    new_user = create_account(db, data)

    return ResponseSchema(
        status_code=status.HTTP_201_CREATED,
        message="Tạo tài khoản thành công",
        error=None,
        data=new_user,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )

@router.post("/auth/login", response_model=TokenResponse)
def login_account(data: LoginRequest, db: Session = Depends(get_db)):
    user = login(db, data)

    access_token, refresh_token = user[0], user[1]

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )