from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(prefix="/health", tags=["Health check"])


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 健康检查
# ----------------------------------------------------------------------------------------------------------------------
# 前段可以通过此请求来获取该服务的健康状态
# ----------------------------------------------------------------------------------------------------------------------
class _HealthCheckRespBody(BaseModel):
    status: Literal["UP"]


@router.get("/check", summary="健康检查")
async def health_check() -> _HealthCheckRespBody:
    """
    the health check endpoint
    """
    return _HealthCheckRespBody(status="UP")
