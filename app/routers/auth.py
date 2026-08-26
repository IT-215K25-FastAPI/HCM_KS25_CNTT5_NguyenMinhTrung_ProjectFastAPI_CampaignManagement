from fastapi import APIRouter, Depends, status
from fastapi.requests import Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.services.auth import create_account, login, refresh_access_token
from app.schemas.auth import RegisterRequest, LoginRequest, RefreshTokenRequest, TokenResponse
from app.schemas.user import UserResponse
from app.core.response import ResponseSchema
from app.db.database import get_db

router = APIRouter(tags=["Authentication"])


@router.post(
    "/auth/register",
    response_model=ResponseSchema[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Đăng ký tài khoản",
    description="Tạo tài khoản mới. Mật khẩu được hash bằng bcrypt (không lưu plain text). "
                "Nếu email đã tồn tại sẽ trả lỗi 400.",
)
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


@router.post(
    "/auth/login",
    response_model=TokenResponse,
    summary="Đăng nhập",
    description="Xác thực email/password. Thành công trả về access_token (hết hạn 15 phút) "
                "và refresh_token (7 ngày). Sai thông tin trả 401, tài khoản bị khóa trả 403. "
                "Chống brute-force: sai 5 lần trong 15 giây sẽ hiện cảnh báo (warning), KHÔNG khóa tài khoản.",
)
def login_account(rq: Request, data: LoginRequest, db: Session = Depends(get_db)):
    # Lấy IP client để tính bộ đếm chống brute-force
    ip_address = rq.client.host if rq.client else "unknown"

    user = login(db, data, ip_address=ip_address)

    access_token, refresh_token, warning = user[0], user[1], user[2]

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        warning=warning,
    )


@router.post(
    "/auth/refresh",
    response_model=TokenResponse,
    summary="Làm mới access token",
    description="Nhận refresh_token (lấy từ lúc login), kiểm tra hợp lệ rồi cấp "
                "access_token MỚI (kèm refresh_token mới - token rotation). "
                "Refresh token hết hạn hoặc không hợp lệ trả 401.",
)
def refresh_token_account(data: RefreshTokenRequest, db: Session = Depends(get_db)):
    access_token, refresh_token = refresh_access_token(db, data.refresh_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )