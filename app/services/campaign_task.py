from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime

from app.core.exception import NotFound, BadRequest, ExistedRequest
from app.models.campaign import Campaign, CampaignMembers
from app.models.campaign_task import CampaignTasks, StatusCampaign
from app.models.user import Users
from app.schemas.campaign_task import CampaignTasksCreate, CampaignTasksUpdate


def create_campaign_task(db: Session, campaign: Campaign, data: CampaignTasksCreate, current_user: Users):
    """Tạo đầu việc mới (thành viên của chiến dịch).
    - Kiểm tra title đã tồn tại trong chiến dịch chưa
    - assignee = chính user tạo"""
    # 1. Kiểm tra title đã tồn tại trong chiến dịch chưa
    existing = db.scalar(
        select(CampaignTasks).where(
            CampaignTasks.campaign_id == campaign.id,
            CampaignTasks.title == data.title,
        )
    )
    if existing:
        raise ExistedRequest(message=f"Đầu việc '{data.title}' đã tồn tại trong chiến dịch")

    # 2. Tạo đầu việc mới (status lấy từ request, mặc định TODO; assignee = user tạo)
    new_task = CampaignTasks(
        campaign_id=campaign.id,
        title=data.title,
        description=data.description,
        assignee_id=current_user.id,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
        created_at=datetime.now(),
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


def get_campaign_task_list(
    db: Session,
    campaign_id: int,
    search: str | None = None,
    task_status: StatusCampaign | None = None,
    priority=None,
    assignee_id: int | None = None,
    sort: str = "created_at",
    order: str = "desc",
    limit: int = 20,
    offset: int = 0,
):
    """Lấy danh sách đầu việc của chiến dịch, hỗ trợ:
    - search theo title
    - filter theo status, priority, assignee
    - sort theo created_at/due_date (asc/desc)
    - phân trang limit/offset"""
    # Bắt đầu: chỉ lấy đầu việc thuộc chiến dịch này (không lộ chiến dịch khác)
    query = select(CampaignTasks).where(
        CampaignTasks.campaign_id == campaign_id
    )

    # Search theo tiêu đề
    if search:
        query = query.where(CampaignTasks.title.like(f"%{search}%"))

    # Filter theo status
    if task_status is not None:
        query = query.where(CampaignTasks.status == task_status)

    # Filter theo priority
    if priority is not None:
        query = query.where(CampaignTasks.priority == priority)

    # Filter theo assignee
    if assignee_id is not None:
        query = query.where(CampaignTasks.assignee_id == assignee_id)

    # Sort: mặc định theo created_at desc (mới nhất trước)
    sort_column = CampaignTasks.due_date if sort == "due_date" else CampaignTasks.created_at
    if order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Phân trang
    query = query.offset(offset).limit(limit)

    return list(db.scalars(query).all())


def get_campaign_task(db: Session, campaign_id: int, task_id: int):
    """Lấy 1 đầu việc, chỉ khi nó thuộc đúng chiến dịch đang xét."""
    task = db.scalar(
        select(CampaignTasks).where(
            CampaignTasks.id == task_id,
            CampaignTasks.campaign_id == campaign_id,
        )
    )
    return task


def update_campaign_task(db: Session, task: CampaignTasks, data: CampaignTasksUpdate):
    """Cập nhật đầu việc: chỉ các field ĐƯỢC GỬI LÊN (khác None) mới đổi.
    Nếu gán assignee thì phải là thành viên của chiến dịch."""
    # 1. Nếu có gán người thực hiện (assignee) -> phải là thành viên của chiến dịch
    if data.assignee_id is not None:
        member = db.scalar(
            select(CampaignMembers).where(
                CampaignMembers.campaign_id == task.campaign_id,
                CampaignMembers.user_id == data.assignee_id,
            )
        )
        if member is None:
            raise BadRequest(message="Người được giao việc phải là thành viên của chiến dịch")
        task.assignee_id = data.assignee_id

    # 2. Cập nhật từng trường được gửi lên
    if data.title is not None:
        task.title = data.title

    if data.description is not None:
        task.description = data.description

    if data.due_date is not None:
        task.due_date = data.due_date

    if data.priority is not None:
        task.priority = data.priority

    if data.status is not None:
        task.status = data.status

    db.commit()
    db.refresh(task)

    return task


def delete_campaign_task(db: Session, task: CampaignTasks):
    """Xóa đầu việc (quyền owner đã được dependency chặn từ trước)."""
    db.delete(task)
    db.commit()

    return task

