from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.enums import CampaignRole


class CampaignMembersBase(BaseModel):
    """Chứa các field DÙNG CHUNG cho cả Create/Update/Response."""
    campaign_id: int
    user_id: int
    role: CampaignRole = CampaignRole.MEMBER


class CampaignMembersCreate(CampaignMembersBase):
    """Tạo mới: kế thừa toàn bộ field của Base."""
    pass


class CampaignMembersUpdate(CampaignMembersBase):
    """Cập nhật: GHI ĐÈ (override) MỌI field của Base thành OPTIONAL."""
    campaign_id: int | None = None
    user_id: int | None = None
    role: CampaignRole | None = None


class CampaignMembersResponse(CampaignMembersBase):
    """Trả về: kế thừa Base + thêm id, joined_at + bật ORM mode."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    joined_at: datetime


class AddMemberRequest(BaseModel):
    """Body khi POST /campaigns/{id}/members (campaign_id lấy từ URL).
    role mặc định MEMBER."""
    user_id: int
    role: CampaignRole = CampaignRole.MEMBER


