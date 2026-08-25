from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime

from app.core.exception import NotFound, BadRequest, ExistedRequest
from app.models.campaign import Campaign, CampaignMembers
from app.models.user import Users
from app.schemas.campaign_member import AddMemberRequest


def add_campaign_member(db: Session, campaign: Campaign, data: AddMemberRequest):
    # 1. Kiểm tra user được thêm có tồn tại không
    user = db.get(Users, data.user_id)
    if user is None:
        raise NotFound(message="Người dùng không tồn tại")

    # 2. Kiểm tra user đã là thành viên chưa (không cho thêm trùng)
    existing = db.scalar(
        select(CampaignMembers).where(
            CampaignMembers.campaign_id == campaign.id,
            CampaignMembers.user_id == data.user_id,
        )
    )
    if existing:
        raise ExistedRequest(message="Người dùng đã là thành viên của chiến dịch")

    # 3. Thêm thành viên mới
    new_member = CampaignMembers(
        campaign_id=campaign.id,
        user_id=data.user_id,
        role=data.role,
        joined_at=datetime.now()
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member


def remove_campaign_member(db: Session, campaign: Campaign, user_id: int):
    # 1. Không cho xóa chính chủ sở hữu chiến dịch
    if user_id == campaign.owner_id:
        raise BadRequest(message="Không thể xóa chủ sở hữu của chiến dịch")

    # 2. Kiểm tra user có phải thành viên không
    member = db.scalar(
        select(CampaignMembers).where(
            CampaignMembers.campaign_id == campaign.id,
            CampaignMembers.user_id == user_id,
        )
    )
    if member is None:
        raise NotFound(message="Người dùng không phải thành viên của chiến dịch")

    # 3. Xóa thành viên
    db.delete(member)
    db.commit()

    return member


def get_campaign_members(db: Session, campaign_id: int):
    """Lấy danh sách thành viên của chiến dịch (kèm role trong chiến dịch)."""
    return list(
        db.scalars(
            select(CampaignMembers).where(
                CampaignMembers.campaign_id == campaign_id
            )
        ).all()
    )


