from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import ResponseValidationError

from app.core.exception import (
    AppException, 
    app_exception_handler, 
    global_exception_handler, 
    http_exception_handler,
    validation_exception_handler
    )
from app.db.database import Base, engine
from app.routers.auth import router as auth_router
from app.routers.user import router as user_router
from app.routers.campaign import router as campaign_router
from app.routers.campaign_task import router as campaign_task_router
from app import models  # noqa: F401 - import models để Base.metadata biết các bảng

app = FastAPI(title="Campaign Management API", description="API quản lý chiến dịch và công việc", version="1.1.1")

Base.metadata.create_all(bind=engine)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(ResponseValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)


@app.get("/check-health")
def check_health():
    return {
        "status": "success",
        "message": "Check health successful",
    }


app.include_router(router=auth_router)
app.include_router(router=user_router)
app.include_router(router=campaign_router)
app.include_router(router=campaign_task_router)

