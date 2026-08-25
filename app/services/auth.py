from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from datetime import datetime, timezone, timedelta
import jwt

from app.schemas.auth import RegisterRequest, LoginRequest
from app.models.user import Users

from app.core.security import verify_password, hash_password
from app.core.config import setting

def create_account(db: Session, data: RegisterRequest):
    user = db.scalar(select(Users).where(Users.email == data.email))

    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tài khoản đã tồn tại"
        )

    password = hash_password(data.password)

    max_id = db.query(func.max(Users.id)).scalar()
    new_id = (max_id or 0) + 1

    new_user = Users(
        id=new_id,
        email=data.email,
        password_hash=password,
        full_name=data.full_name,
        created_at=datetime.now(timezone.utc)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def login(db: Session, data: LoginRequest):
    # 1. Tìm user theo email
    user = db.scalar(select(Users).where(Users.email == data.email))

    # 2. Không tìm thấy user -> trả lỗi 401 (không nói rõ email sai hay mật khẩu sai)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
        )

    # 3. Kiểm tra mật khẩu
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
        )

    # 4. Kiểm tra tài khoản còn hoạt động không
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa",
        )

    # 5. Tạo token
    now = datetime.now(timezone.utc)

    # Access token: hết hạn sau ACCESS_TOKEN_EXPIRE_MINUTES phút (mặc định 15 phút)
    access_expire = now + timedelta(minutes=setting.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_payload = {
        "sub": str(user.id),
        "full_name": user.full_name,
        "role": user.role.value,
        "exp": access_expire,
        "iat": now,
    }
    access_token = jwt.encode(
        access_payload,
        setting.SECRET_KEY,
        algorithm=setting.ALGORITHM,
    )

    # Refresh token: hết hạn sau REFRESH_TOKEN_EXPIRE_DAYS ngày (mặc định 7 ngày)
    refresh_expire = now + timedelta(days=setting.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_payload = {
        "sub": str(user.id),
        "full_name": user.full_name,
        "role": user.role.value,
        "exp": refresh_expire,
        "iat": now,
    }
    refresh_token = jwt.encode(
        refresh_payload,
        setting.SECRET_KEY,
        algorithm=setting.ALGORITHM,
    )

    return access_token, refresh_token
