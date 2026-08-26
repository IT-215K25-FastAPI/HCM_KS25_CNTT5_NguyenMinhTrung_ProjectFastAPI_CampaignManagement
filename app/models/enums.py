from enum import Enum as PyEnum


class Role(str, PyEnum):
    ADMIN = "ADMIN"
    USER = "USER"


class CampaignRole(str, PyEnum):
    """Vai trò của user TRONG CHIẾN DỊCH (bảng CampaignMembers)."""
    OWNER = "OWNER"
    MEMBER = "MEMBER"


class StatusCampaign(str, PyEnum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Priority(str, PyEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
