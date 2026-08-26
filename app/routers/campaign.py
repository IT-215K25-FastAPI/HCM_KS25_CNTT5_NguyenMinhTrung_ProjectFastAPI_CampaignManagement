from fastapi import APIRouter, Depends, Query, status
from fastapi.requests import Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.response import ResponseSchema
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.dependencies.campaign import get_campaign_member, get_campaign_owner
from app.models.campaign import Campaign
from app.models.user import Users
from app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignResponse
from app.schemas.campaign_member import CampaignMembersResponse, AddMemberRequest
from app.services.campaign import created_campaign, get_campaign_list, update_campaign, delete_campaign
from app.services.campaign_member import add_campaign_member, remove_campaign_member, get_campaign_members

router = APIRouter()


# POST /campaigns - user đăng nhập tạo chiến dịch và tự động trở thành OWNER
@router.post(
    "/campaigns",
    response_model=ResponseSchema[CampaignResponse],
    status_code=status.HTTP_201_CREATED,
    tags=["Campaigns"],
    summary="Tạo chiến dịch",
    description="User đăng nhập tạo chiến dịch và tự động trở thành OWNER. "
                "Trùng tên với chiến dịch cùng owner sẽ trả lỗi 409.",
)
def create_campaign(
    rq: Request,
    data: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    campaign = created_campaign(db, data, current_user)

    return ResponseSchema(
        status_code=status.HTTP_201_CREATED,
        message="Tạo chiến dịch thành công",
        error=None,
        data=campaign,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# GET /campaigns - danh sách chiến dịch user là OWNER/MEMBER + search theo tên
@router.get(
    "/campaigns",
    response_model=ResponseSchema[list[CampaignResponse]],
    tags=["Campaigns"],
    summary="Danh sách chiến dịch",
    description="Chỉ trả các chiến dịch mà user đang đăng nhập là OWNER hoặc MEMBER. "
                "Hỗ trợ tìm kiếm theo tên chiến dịch (?search=...).",
)
def get_campaigns(
    rq: Request,
    search: str | None = Query(default=None, description="Tìm theo tên chiến dịch"),
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    campaigns = get_campaign_list(db, current_user, search)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách chiến dịch thành công",
        error=None,
        data=campaigns,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# GET /campaigns/{id} - chi tiết chiến dịch (chỉ thành viên/owner mới xem được)
@router.get(
    "/campaigns/{campaign_id}",
    response_model=ResponseSchema[CampaignResponse],
    tags=["Campaigns"],
    summary="Chi tiết chiến dịch",
    description="Chỉ thành viên hoặc OWNER của chiến dịch mới xem được. "
                "Không phải thành viên trả 403, chiến dịch không tồn tại trả 404.",
)
def get_campaign_detail(
    rq: Request,
    campaign: Campaign = Depends(get_campaign_member),
):
    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin chiến dịch thành công",
        error=None,
        data=campaign,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# PUT / PATCH /campaigns/{id} - cập nhật chiến dịch (chỉ OWNER)
# Đặc tả API yêu cầu cả PUT lẫn PATCH, logic y hệt nhau
@router.put(
    "/campaigns/{campaign_id}",
    response_model=ResponseSchema[CampaignResponse],
    tags=["Campaigns"],
    summary="Cập nhật chiến dịch (PUT)",
    description="Chỉ OWNER mới được cập nhật. Chỉ cập nhật các field được gửi lên (khác None).",
)
@router.patch(
    "/campaigns/{campaign_id}",
    response_model=ResponseSchema[CampaignResponse],
    tags=["Campaigns"],
    summary="Cập nhật chiến dịch (PATCH)",
    description="Logic y hệt PUT: chỉ OWNER mới được cập nhật, chỉ cập nhật các field được gửi lên (khác None).",
)
def update_campaign_endpoint(
    rq: Request,
    data: CampaignUpdate,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_owner),
):
    updated = update_campaign(db, campaign, data)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Cập nhật chiến dịch thành công",
        error=None,
        data=updated,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# DELETE /campaigns/{id} - xóa chiến dịch (chỉ OWNER)
@router.delete(
    "/campaigns/{campaign_id}",
    response_model=ResponseSchema[None],
    tags=["Campaigns"],
    summary="Xóa chiến dịch",
    description="Chỉ OWNER mới được xóa. Member và task của chiến dịch sẽ tự bị xóa theo (cascade).",
)
def delete_campaign_endpoint(
    rq: Request,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_owner),
):
    delete_campaign(db, campaign)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Xóa chiến dịch thành công",
        error=None,
        data=None,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# POST /campaigns/{id}/members - owner thêm thành viên (không cho thêm trùng)
@router.post(
    "/campaigns/{campaign_id}/members",
    response_model=ResponseSchema[CampaignMembersResponse],
    status_code=status.HTTP_201_CREATED,
    tags=["Campaign Members"],
    summary="Thêm thành viên",
    description="Chỉ OWNER mới thêm được. User đã là thành viên trả 409, user không tồn tại trả 404.",
)
def add_member(
    rq: Request,
    data: AddMemberRequest,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_owner),
):
    member = add_campaign_member(db, campaign, data)

    return ResponseSchema(
        status_code=status.HTTP_201_CREATED,
        message="Thêm thành viên thành công",
        error=None,
        data=member,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# DELETE /campaigns/{id}/members/{user_id} - owner xóa thành viên
@router.delete(
    "/campaigns/{campaign_id}/members/{user_id}",
    response_model=ResponseSchema[None],
    tags=["Campaign Members"],
    summary="Xóa thành viên",
    description="Chỉ OWNER mới xóa được. Không cho xóa chính owner (trả 400), "
                "user không phải thành viên trả 404.",
)
def remove_member(
    rq: Request,
    user_id: int,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_owner),
):
    remove_campaign_member(db, campaign, user_id)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Xóa thành viên thành công",
        error=None,
        data=None,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )


# GET /campaigns/{id}/members - danh sách thành viên và role (chỉ member/owner xem được)
@router.get(
    "/campaigns/{campaign_id}/members",
    response_model=ResponseSchema[list[CampaignMembersResponse]],
    tags=["Campaign Members"],
    summary="Danh sách thành viên",
    description="Chỉ thành viên/owner mới xem được danh sách. Trả về user_id và role trong chiến dịch.",
)
def get_members(
    rq: Request,
    db: Session = Depends(get_db),
    campaign: Campaign = Depends(get_campaign_member),
):
    members = get_campaign_members(db, campaign.id)

    return ResponseSchema(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách thành viên thành công",
        error=None,
        data=members,
        path=rq.url.path,
        timestamp=datetime.now().isoformat()
    )
