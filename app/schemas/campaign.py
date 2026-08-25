from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime


class CampaignBase(BaseModel):
    """Chứa các field DÙNG CHUNG cho cả Create/Update/Response."""
    name: str = Field(min_length=1, max_length=100, description="Tên chiến dịch (1-100 ký tự)")
    description: str | None = Field(default=None, max_length=500)

    @field_validator("name")
    def name_khong_duoc_trong(cls, value):
        # Chặn chuỗi rỗng "" hoặc chuỗi chỉ toàn dấu cách "   "
        if value is None:
            return value
        if value.strip() == "":
            raise ValueError("Tên chiến dịch không được để trống")
        return value.strip()


class CampaignCreate(CampaignBase):
    """Tạo mới: kế thừa Base (owner_id tự lấy từ user đang đăng nhập)."""
    pass


class CampaignUpdate(CampaignBase):
    """Cập nhật: GHI ĐÈ (override) MỌI field của Base thành OPTIONAL."""
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class CampaignResponse(CampaignBase):
    """Trả về: kế thừa Base + thêm id, owner_id, created_at + bật ORM mode."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime


