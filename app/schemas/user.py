from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from app.models.user import Role


class UserBase(BaseModel):
    """Chứa các field DÙNG CHUNG cho cả Create/Update/Response."""
    email: EmailStr
    full_name: str
    role: Role = Role.USER


class UserCreate(UserBase):
    """Tạo mới: kế thừa Base + thêm password (bắt buộc)."""
    password: str


class UserUpdate(UserBase):
    """Cập nhật: GHI ĐÈ (override) MỌI field của Base thành OPTIONAL."""
    email: EmailStr | None = None
    full_name: str | None = None
    role: Role | None = None
    password: str | None = None
    is_active: bool | None = None


class UserResponse(UserBase):
    """Trả về: kế thừa Base + thêm id, is_active, created_at + bật ORM mode."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime

