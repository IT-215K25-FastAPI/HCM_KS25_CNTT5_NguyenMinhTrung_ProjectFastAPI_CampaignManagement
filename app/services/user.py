from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.models.user import Users


def get_user_list(
    db: Session,
    search: str | None = None,
    is_active: bool | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Users]:

    # Bước 1: Lấy danh sách id thỏa điều kiện
    # Chỉ chọn cột id để query nhanh hơn
    id_query = select(Users.id)

    # Nếu có từ khóa tìm kiếm: tìm theo full_name HOẶC email (chứa từ khóa)
    if search:
        pattern = f"%{search}%"
        id_query = id_query.where(
            or_(
                Users.full_name.like(pattern),
                Users.email.like(pattern),
            )
        )

    if is_active is not None:
        id_query = id_query.where(Users.is_active == is_active)

    id_query = id_query.offset(skip).limit(limit)

    user_ids = list(db.scalars(id_query).all())

    # Bước 2: Dùng db.scalar() lấy từng user theo id
    users = []
    for user_id in user_ids:
        # db.scalar() trả về 1 bản ghi duy nhất (hoặc None nếu không tồn tại)
        user = db.scalar(select(Users).where(Users.id == user_id))
        if user is not None:
            users.append(user)

    return users

