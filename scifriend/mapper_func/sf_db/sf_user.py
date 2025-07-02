from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from scifriend.mapper_model.sf_db.sf_user import UserModel


async def select_by_username(
    db_session: AsyncSession, username: str
) -> UserModel | None:
    stmt = select(UserModel).filter_by(username=username)
    cursor = await db_session.execute(stmt)
    return cursor.scalar_one_or_none()


async def select_by_uid(
    db_session: AsyncSession, uid: str
) -> UserModel | None:
    stmt = select(UserModel).filter_by(uid=uid)
    cursor = await db_session.execute(stmt)
    return cursor.scalar_one_or_none()
    
