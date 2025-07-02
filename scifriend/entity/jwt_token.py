from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from scifriend.consts.user import UserRoleEnum


class JwtTokenPayloadBase(BaseModel):
    """
    JWT 令牌的 payload
    """
    sub: str = Field(description="用户 ID") 
    exp: datetime = Field(description="令牌过期时间")
    sf_token: Literal["access", "refresh"] = Field(description="令牌类型")


class AccessTokenPayload(JwtTokenPayloadBase):
    """
    AccessToken 的 payload
    """
    sf_un: str = Field(description="用户名")
    sf_role: UserRoleEnum = Field(description="用户角色")


class RefreshTokenPayload(JwtTokenPayloadBase):
    """
    RefreshToken 的 payload
    """
    pass
