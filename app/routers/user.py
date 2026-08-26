from fastapi import APIRouter, Depends, Query, status
from fastapi import Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.response import ResponseSchema
from app.db.database import get_db
from app.dependencies.auth import get_current_user, get_current_admin
from app.models.user import Users
from app.schemas.user import UserResponse
from app.services.user import get_user_list

router = APIRouter(tags=["Users"])


# GET /users/me - trả thông tin người dùng hiện tại (ai đăng nhập cũng dùng được)
@router.get(
    "/users/me",
    response_model=ResponseSchema[UserResponse],
    summary="Thông tin cá nhân",
    description="Trả thông tin user đang đăng nhập. KHÔNG lộ password_hash.",
)
def get_my_profile(
    rq: Request, current_user: Users = Depends(get_current_user),
):
    # UserResponse không có field password_hash nên không lộ mật khẩu
    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin người dùng thành công",
        error=None,
        data=current_user,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


@router.get(
    "/users",
    response_model=ResponseSchema[list[UserResponse]],
    summary="Danh sách người dùng (Admin)",
    description="Chỉ ADMIN mới được xem. Hỗ trợ tìm theo tên/email, lọc trạng thái hoạt động, "
                "phân trang skip/limit.",
)
def get_users(
    rq: Request,
    search: str | None = Query(default=None, description="Tìm theo tên hoặc email"),
    is_active: bool | None = Query(default=None, description="Lọc theo trạng thái hoạt động"),
    skip: int = Query(default=0, ge=0, description="Bỏ qua bao nhiêu bản ghi đầu"),
    limit: int = Query(default=20, ge=1, le=100, description="Số bản ghi tối đa trả về"),
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_admin),
):
    # current_user chỉ dùng để ép buộc phải là Admin (dependency tự kiểm tra role)

    users = get_user_list(
        db,
        search=search,
        is_active=is_active,
        skip=skip,
        limit=limit,
    )

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách người dùng thành công",
        error=None,
        data=users,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )

