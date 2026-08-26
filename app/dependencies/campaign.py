from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.exception import NotFound, Forbidden
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.models.campaign import Campaign, CampaignMembers
from app.models.campaign_task import CampaignTasks
from app.models.user import Users


def get_campaign_member(
    campaign_id: int,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Campaign:
    """Phân quyền: chỉ THÀNH VIÊN hoặc OWNER của chiến dịch mới được đi qua."""
    # 1. Kiểm tra chiến dịch có tồn tại không
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise NotFound(message="Chiến dịch không tồn tại")

    # 2. Owner luôn được xem
    if campaign.owner_id == current_user.id:
        return campaign

    # 3. Kiểm tra user có phải thành viên không
    member = db.scalar(
        select(CampaignMembers).where(
            CampaignMembers.campaign_id == campaign_id,
            CampaignMembers.user_id == current_user.id,
        )
    )
    if member is None:
        raise Forbidden(message="Bạn không phải thành viên của chiến dịch này")

    return campaign


def get_campaign_owner(
    campaign_id: int,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Campaign:
    """Phân quyền: chỉ OWNER của chiến dịch mới được đi qua."""
    # 1. Kiểm tra chiến dịch có tồn tại không
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise NotFound(message="Chiến dịch không tồn tại")

    # 2. Kiểm tra user có phải owner không
    if campaign.owner_id != current_user.id:
        raise Forbidden(message="Chỉ chủ sở hữu chiến dịch mới có quyền thực hiện")

    return campaign


def get_task_in_campaign(
    task_id: int,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CampaignTasks:
    """Phân quyền task: chỉ THÀNH VIÊN của chiến dịch chứa task mới xem được."""
    # 1. Kiểm tra task có tồn tại không
    task = db.get(CampaignTasks, task_id)
    if task is None:
        raise NotFound(message="Đầu việc không tồn tại")

    # 2. Lấy chiến dịch chứa task
    campaign = db.get(Campaign, task.campaign_id)
    if campaign is None:
        raise NotFound(message="Chiến dịch không tồn tại")

    # 3. Owner luôn được xem
    if campaign.owner_id == current_user.id:
        return task

    # 4. Kiểm tra user có phải thành viên không
    member = db.scalar(
        select(CampaignMembers).where(
            CampaignMembers.campaign_id == campaign.id,
            CampaignMembers.user_id == current_user.id,
        )
    )
    if member is None:
        raise Forbidden(message="Bạn không thuộc chiến dịch chứa đầu việc này")

    return task


def get_task_in_campaign_owner(
    task_id: int,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CampaignTasks:
    """Phân quyền task: chỉ OWNER của chiến dịch mới CẬP NHẬT/XÓA được."""
    # 1. Kiểm tra task có tồn tại không
    task = db.get(CampaignTasks, task_id)
    if task is None:
        raise NotFound(message="Đầu việc không tồn tại")

    # 2. Lấy chiến dịch chứa task
    campaign = db.get(Campaign, task.campaign_id)
    if campaign is None:
        raise NotFound(message="Chiến dịch không tồn tại")

    # 3. Kiểm tra user có phải owner không
    if campaign.owner_id != current_user.id:
        raise Forbidden(message="Chỉ chủ sở hữu chiến dịch mới có quyền thực hiện")

    return task
