from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.campaign_task import StatusCampaign, Priority


class CampaignTasksBase(BaseModel):
    """Chứa các field DÙNG CHUNG cho cả Create/Update/Response."""
    campaign_id: int
    title: str
    description: str | None = None
    assignee_id: int | None = None
    status: StatusCampaign = StatusCampaign.TODO
    priority: Priority = Priority.MEDIUM
    due_date: datetime | None = None


class CampaignTasksCreate(CampaignTasksBase):
    """Tạo mới: kế thừa toàn bộ field của Base."""
    pass


class CampaignTasksUpdate(CampaignTasksBase):
    """Cập nhật: GHI ĐÈ (override) MỌI field của Base thành OPTIONAL."""
    campaign_id: int | None = None
    title: str | None = None
    description: str | None = None
    assignee_id: int | None = None
    status: StatusCampaign | None = None
    priority: Priority | None = None
    due_date: datetime | None = None


class CampaignTasksResponse(CampaignTasksBase):
    """Trả về: kế thừa Base + thêm id, created_at + bật ORM mode."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime

