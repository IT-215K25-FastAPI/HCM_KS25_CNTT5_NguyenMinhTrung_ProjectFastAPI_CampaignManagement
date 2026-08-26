from fastapi import APIRouter, Depends, Query, status
from fastapi.requests import Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.response import ResponseSchema
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.campaign import (
    get_campaign_member,
    get_task_in_campaign,
    get_task_in_campaign_owner,
)
from app.models.campaign import Campaign
from app.models.campaign_task import CampaignTasks, StatusCampaign, Priority
from app.models.user import Users
from app.schemas.campaign_task import (
    CampaignTasksCreate,
    CampaignTasksUpdate,
    CampaignTasksResponse,
)
from app.services.campaign_task import (
    create_campaign_task,
    get_campaign_task_list,
    update_campaign_task,
    delete_campaign_task,
)

router = APIRouter(tags=["Campaign Tasks"])


# POST /campaigns/{id}/campaign-tasks - thành viên tạo đầu việc (assignee = user tạo)
@router.post(
    "/campaigns/{campaign_id}/campaign-tasks",
    response_model=ResponseSchema[CampaignTasksResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Tạo đầu việc",
    description="Thành viên của chiến dịch tạo đầu việc. "
                "Người tạo tự động trở thành assignee, status mặc định TODO. "
                "Trùng tiêu đề trong cùng chiến dịch trả lỗi 409.",
)
def create_task(
    rq: Request,
    data: CampaignTasksCreate,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_member),
    current_user: Users = Depends(get_current_user),
):
    new_task = create_campaign_task(db, campaign, data, current_user)

    return ResponseSchema(
        status_code=status.HTTP_201_CREATED,
        message="Tạo đầu việc thành công",
        error=None,
        data=new_task,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# GET /campaigns/{id}/campaign-tasks - danh sách đầu việc của chiến dịch
# hỗ trợ: search title, filter status/priority/assignee, sort, phân trang
@router.get(
    "/campaigns/{campaign_id}/campaign-tasks",
    response_model=ResponseSchema[list[CampaignTasksResponse]],
    summary="Danh sách đầu việc",
    description="Trả đầu việc thuộc chiến dịch. Hỗ trợ kết hợp nhiều điều kiện:\n"
                "- search: tìm theo tiêu đề\n"
                "- status: TODO/IN_PROGRESS/DONE\n"
                "- priority: LOW/MEDIUM/HIGH\n"
                "- assignee_id: lọc theo người thực hiện\n"
                "- sort: created_at hoặc due_date, order: asc/desc\n"
                "- limit/offset: phân trang",
)
def get_tasks(
    rq: Request,
    search: str | None = Query(default=None, description="Tìm theo tiêu đề"),
    task_status: StatusCampaign | None = Query(default=None, alias="status", description="Lọc theo trạng thái"),
    priority: Priority | None = Query(default=None, description="Lọc theo độ ưu tiên"),
    assignee_id: int | None = Query(default=None, description="Lọc theo người thực hiện"),
    sort: str = Query(default="created_at", description="Sắp xếp theo created_at hoặc due_date"),
    order: str = Query(default="desc", description="asc hoặc desc"),
    limit: int = Query(default=20, ge=1, le=100, description="Số bản ghi tối đa"),
    offset: int = Query(default=0, ge=0, description="Bỏ qua bao nhiêu bản ghi đầu"),
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_member),
):
    tasks = get_campaign_task_list(
        db,
        campaign_id=campaign.id,
        search=search,
        task_status=task_status,
        priority=priority,
        assignee_id=assignee_id,
        sort=sort,
        order=order,
        limit=limit,
        offset=offset,
    )

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách đầu việc thành công",
        error=None,
        data=tasks,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# GET /campaign-tasks/{id} - chi tiết đầu việc (chỉ thành viên chiến dịch chứa nó)
@router.get(
    "/campaign-tasks/{task_id}",
    response_model=ResponseSchema[CampaignTasksResponse],
    summary="Chi tiết đầu việc",
    description="Kiểm tra user thuộc chiến dịch chứa đầu việc trước khi trả dữ liệu. "
                "Không thuộc chiến dịch trả 403, đầu việc không tồn tại trả 404.",
)
def get_task_detail(
    rq: Request,
    task: CampaignTasks = Depends(get_task_in_campaign),
):
    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin đầu việc thành công",
        error=None,
        data=task,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# PATCH /campaign-tasks/{id} - cập nhật đầu việc (chỉ OWNER chiến dịch)
@router.patch(
    "/campaign-tasks/{task_id}",
    response_model=ResponseSchema[CampaignTasksResponse],
    summary="Cập nhật đầu việc",
    description="Chỉ OWNER chiến dịch mới cập nhật. Chỉ cập nhật các field được gửi lên (khác None). "
                "Gán assignee phải là thành viên của chiến dịch (không thì trả 400).",
)
def update_task(
    rq: Request,
    data: CampaignTasksUpdate,
    db: Session = Depends(get_db),
    task: CampaignTasks = Depends(get_task_in_campaign_owner),
):
    updated = update_campaign_task(db, task, data)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Cập nhật đầu việc thành công",
        error=None,
        data=updated,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# DELETE /campaign-tasks/{id} - xóa đầu việc (chỉ OWNER chiến dịch)
@router.delete(
    "/campaign-tasks/{task_id}",
    response_model=ResponseSchema[None],
    summary="Xóa đầu việc",
    description="Chỉ OWNER chiến dịch mới được xóa. Đầu việc không tồn tại trả 404.",
)
def delete_task(
    rq: Request,
    db: Session = Depends(get_db),
    task: CampaignTasks = Depends(get_task_in_campaign_owner),
):
    delete_campaign_task(db, task)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Xóa đầu việc thành công",
        error=None,
        data=None,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )

