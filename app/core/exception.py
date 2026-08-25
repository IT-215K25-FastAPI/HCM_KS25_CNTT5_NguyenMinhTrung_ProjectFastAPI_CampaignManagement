from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from datetime import datetime

from app.core.response import ResponseError

class AppException(Exception):
    def __init__(self, status_code: int, message: str, error_code: str = "APP_ERROR"):
        self.status_code = status_code
        self.message = message
        self.error_code = error_code

class NotFound(AppException):
    def __init__(self, message: str = "Không tìm thấy dữ liệu", error_code: str = "NOT_FOUND"):
        super().__init__(status_code=404, message=message, error_code=error_code)

class BadRequest(AppException):
    def __init__(self, message: str = "Yêu cầu không hợp lệ", error_code: str = "BAD_REQUEST"):
        super().__init__(status_code=400, message=message, error_code=error_code)

class Forbidden(AppException):
    def __init__(self, message: str = "Bạn không có quyền truy cập vào tài nguyên này", error_code: str = "FORBIDDEN"):
        super().__init__(status_code=403, message=message, error_code=error_code)

class ValidateRequest(AppException):
    def __init__(self, message: str = "Định dạng dữ liệu không hợp lệ", error_code: str = "Unprocessable Content"):
        super().__init__(status_code=422, message=message, error_code=error_code)

class ExistedRequest(AppException):
    def __init__(self, message: str = "Tài khoản đã tồn tại trong hệ thống", error_code: str = "Conflict Data"):
        super().__init__(status_code=409, message=message, error_code=error_code)

def make_error_model(rq: Request, status_code: int, message: str, error_code: str):
    return JSONResponse(
        status_code=status_code,
        content=ResponseError(
            status_code=status_code,
            message=message,
            error=error_code,
            data=None,
            path=rq.url.path,
            timestamp=datetime.now()
        ).model_dump(mode="json")
    )

async def app_exception_handler(rq: Request, exc: AppException):
    return make_error_model(rq, exc.status_code, exc.message, exc.error_code)

async def http_exception_handler(rq: Request, exc: HTTPException):
    return make_error_model(rq, exc.status_code, str(exc.detail), "HTTP_ERROR")

async def global_exception_handler(rq: Request, exc: Exception):
    return make_error_model(rq, 500, "Lỗi hệ thống không xác định được", "INTERNAL SERVER ERROR")

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_err = exc.errors()[0] if exc.errors() else {}
    field_name = first_err.get('loc', [])[-1] if first_err.get('loc') else 'dữ liệu'
    msg = f"Lỗi trường '{field_name}': {first_err.get('msg')}"
    return make_error_model(request, 422, msg, "VALIDATION_ERROR")
