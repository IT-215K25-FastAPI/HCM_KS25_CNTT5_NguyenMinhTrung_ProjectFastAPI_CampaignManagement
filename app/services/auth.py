from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone, timedelta
import jwt

from app.schemas.auth import RegisterRequest, LoginRequest
from app.models.user import Users

from app.core.security import verify_password, hash_password
from app.core.config import setting
from app.core.rate_limit import login_rate_limiter


def _create_access_token(user: Users) -> str:
    """Tạo access token (hết hạn sau ACCESS_TOKEN_EXPIRE_MINUTES phút)."""
    now = datetime.now(timezone.utc)
    access_expire = now + timedelta(minutes=setting.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_payload = {
        "sub": str(user.id),
        "full_name": user.full_name,
        "role": user.role.value,
        "exp": access_expire,
        "iat": now,
    }
    return jwt.encode(
        access_payload,
        setting.SECRET_KEY,
        algorithm=setting.ALGORITHM,
    )


def _create_refresh_token(user: Users) -> str:
    """Tạo refresh token (hết hạn sau REFRESH_TOKEN_EXPIRE_DAYS ngày)."""
    now = datetime.now(timezone.utc)
    refresh_expire = now + timedelta(days=setting.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_payload = {
        "sub": str(user.id),
        "full_name": user.full_name,
        "role": user.role.value,
        "exp": refresh_expire,
        "iat": now,
    }
    return jwt.encode(
        refresh_payload,
        setting.SECRET_KEY,
        algorithm=setting.ALGORITHM,
    )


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

    # Bọc commit để chống lỗi 500 khi 2 user đăng ký cùng lúc
    # (id hoặc email trùng -> IntegrityError)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tài khoản đã tồn tại"
        )

    db.refresh(new_user)

    return new_user


# Thông báo cảnh báo khi phát hiện nhiều lần đăng nhập sai (mức demo)
WARNING_LOGIN_ATTEMPTS = "Cảnh báo: phát hiện nhiều lần đăng nhập sai. Vui lòng kiểm tra lại thông tin đăng nhập."


def _warning_if_exceeded(email: str, ip_address: str) -> str | None:
    """Trả thông báo cảnh báo nếu số lần sai đã vượt ngưỡng, ngược lại None."""
    if login_rate_limiter.exceeded(email, ip_address):
        return WARNING_LOGIN_ATTEMPTS
    return None


def login(db: Session, data: LoginRequest, ip_address: str = "unknown"):
    # 0. Chống brute-force (CHỈ CẢNH BÁO, KHÔNG KHÓA):
    #    nếu đã vượt ngưỡng số lần sai thì thêm thông báo cảnh báo vào response
    warning = _warning_if_exceeded(data.email, ip_address)

    # 1. Tìm user theo email
    user = db.scalar(select(Users).where(Users.email == data.email))

    # 2. Không tìm thấy user -> trả lỗi 401 (không nói rõ email sai hay mật khẩu sai)
    if not user:
        login_rate_limiter.record_failure(data.email, ip_address)
        detail = "Email hoặc mật khẩu không đúng"
        w = _warning_if_exceeded(data.email, ip_address)
        if w:
            detail += ". " + w
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
        )

    # 3. Kiểm tra mật khẩu
    if not verify_password(data.password, user.password_hash):
        login_rate_limiter.record_failure(data.email, ip_address)
        detail = "Email hoặc mật khẩu không đúng"
        w = _warning_if_exceeded(data.email, ip_address)
        if w:
            detail += ". " + w
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
        )

    # 4. Kiểm tra tài khoản còn hoạt động không
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa",
        )

    # 5. Đăng nhập thành công -> reset bộ đếm sai
    login_rate_limiter.record_success(data.email, ip_address)

    # 6. Tạo token
    access_token = _create_access_token(user)
    refresh_token = _create_refresh_token(user)

    return access_token, refresh_token, warning


def refresh_access_token(db: Session, refresh_token: str):
    """Cấp lại access_token + refresh_token mới từ refresh token cũ.
    Refresh token hết hạn / không hợp lệ -> trả 401."""
    try:
        payload = jwt.decode(
            refresh_token,
            setting.SECRET_KEY,
            algorithms=[setting.ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token đã hết hạn",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token không hợp lệ",
        )

    # Lấy user từ sub trong token
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token không hợp lệ",
        )

    user = db.get(Users, int(user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Người dùng không tồn tại",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa",
        )

    # Cấp cặp token mới (token rotation: access mới + refresh mới)
    new_access = _create_access_token(user)
    new_refresh = _create_refresh_token(user)

    return new_access, new_refresh

