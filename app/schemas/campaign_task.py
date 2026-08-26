from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime
from app.models.campaign_task import StatusCampaign, Priority


class CampaignTasksBase(BaseModel):
    """Chứa các field DÙNG CHUNG cho Create/Response."""
    title: str = Field(min_length=1, max_length=100, description="Tiêu đề đầu việc (1-100 ký tự)")
    description: str | None = Field(default=None, max_length=500)
    due_date: datetime | None = None
    priority: Priority = Priority.MEDIUM

    @field_validator("title")
    def title_khong_duoc_trong(cls, value):
        # Chặn chuỗi rỗng "" hoặc chỉ toàn dấu cách "   "
        if value is None:
            return value
        if value.strip() == "":
            raise ValueError("Tiêu đề đầu việc không được để trống")
        return value.strip()


class CampaignTasksCreate(CampaignTasksBase):
    """Tạo mới: thành viên nhập title, description, due_date, priority.
    - status mặc định TODO (nếu không gửi lên); gửi giá trị sai sẽ bị 422
    - assignee = chính user tạo (ở service)
    - campaign_id lấy từ URL path"""
    status: StatusCampaign = StatusCampaign.TODO


class CampaignTasksUpdate(CampaignTasksBase):
    """Cập nhật: chỉ các field ĐƯỢC GỬI LÊN mới đổi (khác None)."""
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    due_date: datetime | None = None
    priority: Priority | None = None
    status: StatusCampaign | None = None
    assignee_id: int | None = None


class CampaignTasksResponse(CampaignTasksBase):
    """Trả về: kế thừa Base + id, campaign_id, assignee_id, status, created_at."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    assignee_id: int | None
    status: StatusCampaign
    created_at: datetime


