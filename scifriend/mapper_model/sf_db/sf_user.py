from datetime import datetime
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column

from scifriend.consts.user import UserRoleEnum
from scifriend.entity.user import UserEntity
from scifriend.mapper_model.sf_db.base import SciFriendSQLTableBase


class UserModel(SciFriendSQLTableBase):
    __tablename__ = "sf_user"
    
    uid: Mapped[str] = mapped_column(
        primary_key=True, comment="唯一 ID"
    )
    hashed_password: Mapped[str | None] = mapped_column(
        nullable=True, comment="经过 hash 之后的密码, None 表示用户未开通密码认证"
    )
    username: Mapped[str] = mapped_column(
        nullable=False, comment="用户自己定的 username，可以不频繁地改动"
    )
    screen_name: Mapped[str] = mapped_column(
        nullable=False, comment="显示在界面中的名称"
    )
    email: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="邮箱，None 表示未开启邮箱认证"
    )
    phone: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="手机号，None 表示未开启手机认证"
    )
    role: Mapped[UserRoleEnum] = mapped_column(
        nullable=False, comment="用户的角色，如 学生/教师"
    )
    level: Mapped[int | None] = mapped_column(
        default=None, nullable=True, comment="当前所处的级别，如学生是几年级。None 表示还未选择"
    )
    disabled: Mapped[bool] = mapped_column(
        default=False, nullable=False, comment="用户被关闭"
    )
    disabled_reason: Mapped[str] = mapped_column(
        default="", nullable=False, comment="用户被关闭的原因"
    )
    add_time: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False, comment="添加这条数据库 tuple 的时间"
    )

    def to_entity(self) -> UserEntity:
        return UserEntity(
            uid=self.uid,
            hashed_password=self.hashed_password,
            username=self.username,
            screen_name=self.screen_name,
            email=self.email,
            phone=self.phone,
            role=self.role,
            level=self.level,
            disabled=self.disabled,
            disabled_reason=self.disabled_reason,
            add_time=self.add_time,
        )
