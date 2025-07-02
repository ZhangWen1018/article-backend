from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase


class SciFriendSQLTableBase(AsyncAttrs, DeclarativeBase):
    """
    所有 SciFriend 数据库的 ORM 类的基类
    """
    pass
