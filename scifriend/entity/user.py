from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from scifriend.consts.user import UserRoleEnum


class UserBase(BaseModel):
    uid: str = Field(description="唯一 ID")
    username: str = Field(description="用户自己定的 username，可以不频繁地改动")
    screen_name: str = Field(description="显示在界面中的名称")
    email: str | None = Field(default=None, description="邮箱，None 表示未开启邮箱认证")
    phone: str | None = Field(default=None, description="手机号，None 表示未开启手机认证")
    role: UserRoleEnum = Field(description="用户的角色，如 学生/教师")
    level: int | None = Field(default=None, description="当前所处的级别，如学生是几年级。None 表示还未选择")


class UserEntity(UserBase):
    hashed_password: str | None = Field(description="经过 hash 之后的密码, None 表示用户未开通密码认证")
    disabled: bool = Field(default=False, description="用户被关闭")
    disabled_reason: str = Field(default="", description="用户被关闭的原因")
    add_time: datetime = Field(description="用户被添加到数据库的时间")


class UserCreate(UserBase):
    password: str = Field(description="用户密码")

