from sqlalchemy.orm import Session
from sqlalchemy import select, or_, func
from datetime import datetime

from app.core.exception import ExistedRequest
from app.models.campaign import Campaign, CampaignMembers
from app.models.enums import CampaignRole
from app.models.user import Users
from app.schemas.campaign import CampaignCreate, CampaignUpdate


def created_campaign(db: Session, data: CampaignCreate, current_user: Users):
    # Kiểm tra campaign đã tồn tại chưa: cùng TÊN và cùng OWNER
    # (mỗi user không được tạo 2 campaign trùng tên)
    existing = db.scalar(
        select(Campaign).where(
            Campaign.name == data.name,
            Campaign.owner_id == current_user.id,
        )
    )

    if existing:
        raise ExistedRequest(message=f"Chiến dịch '{data.name}' đã tồn tại")

    # Tạo campaign mới, owner = chính user đang đăng nhập
    new_campaign = Campaign(
        name=data.name,
        description=data.description,
        owner_id=current_user.id,
        created_at=datetime.now()
    )

    db.add(new_campaign)
    db.flush()  # lấy id campaign trước khi thêm owner vào bảng member

    # Owner tự động trở thành thành viên của chiến dịch với vai trò OWNER
    owner_member = CampaignMembers(
        campaign_id=new_campaign.id,
        user_id=current_user.id,
        role=CampaignRole.OWNER,
        joined_at=datetime.now(),
    )
    db.add(owner_member)

    db.commit()
    db.refresh(new_campaign)

    return new_campaign


def get_campaign_list(db: Session, current_user: Users, search: str | None = None):
    """Lấy các chiến dịch mà user là OWNER hoặc MEMBER, có search theo tên."""
    # Lấy id các chiến dịch user đang là thành viên
    member_campaign_ids = select(CampaignMembers.campaign_id).where(
        CampaignMembers.user_id == current_user.id
    )

    query = select(Campaign).where(
        or_(
            Campaign.owner_id == current_user.id,   # user là owner
            Campaign.id.in_(member_campaign_ids),   # user là member
        )
    )

    # Search theo tên chiến dịch
    if search:
        query = query.where(Campaign.name.like(f"%{search}%"))

    return list(db.scalars(query).all())


def update_campaign(db: Session, campaign: Campaign, data: CampaignUpdate):
    """Cập nhật chiến dịch (quyền owner đã được dependency chặn từ trước).
    Chỉ cập nhật field được gửi lên (khác None), tránh set NULL làm mất dữ liệu."""
    if data.name is not None:
        campaign.name = data.name

    if data.description is not None:
        campaign.description = data.description

    db.commit()
    db.refresh(campaign)

    return campaign


def delete_campaign(db: Session, campaign: Campaign):
    """Xóa chiến dịch (quyền owner đã được dependency chặn từ trước)."""
    db.delete(campaign)
    db.commit()

    return campaign

