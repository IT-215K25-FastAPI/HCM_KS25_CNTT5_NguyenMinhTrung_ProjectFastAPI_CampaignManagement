from typing import Generic, TypeVar
from pydantic import BaseModel
from fastapi.requests import Request
from datetime import datetime

T = TypeVar("T")


class ResponseSchema(BaseModel, Generic[T]):
    status_code: int
    message: str
    error: str | None = None
    data: T | None = None
    path: str
    timestamp: datetime

class ResponseError(BaseModel):
    status_code: int
    message: str
    error: str
    data: None = None
    path: str
    timestamp: datetime