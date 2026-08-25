from enum import Enum as PyEnum


class Role(str, PyEnum):
    ADMIN = "ADMIN"
    USER = "USER"


class StatusCampaign(str, PyEnum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Priority(str, PyEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
