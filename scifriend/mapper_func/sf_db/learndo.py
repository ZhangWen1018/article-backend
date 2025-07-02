from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from scifriend.mapper_model.sf_db import LearnDoModel


async def select_by_article_id(
    db_session: AsyncSession, article_id: int
) -> Sequence[LearnDoModel]:
    stmt = select(LearnDoModel).filter_by(article_id=article_id)
    cursor = await db_session.execute(stmt)
    return cursor.scalars().all()


async def bucket_select_by_article_and_audience(
    db_session: AsyncSession, article_ids: Sequence[int], target_audience: int
) -> Sequence[LearnDoModel]:
    """
    查询 article id ∈ article_ids 且 target_audience ∈ target_audience 的记录
    :param db_session: _description_
    :param article_ids: _description_
    :param target_audience: _description_
    :return: _description_
    """
    stmt = (
        select(LearnDoModel)
        .filter(LearnDoModel.target_audience == target_audience)
        .filter(LearnDoModel.article_id.in_(article_ids))
    )
    cursor = await db_session.execute(stmt)
    return cursor.scalars().all()


async def select_by_article_and_audience(
    db_session: AsyncSession, article_id: int, target_audience: int
) -> LearnDoModel | None:
    stmt = select(LearnDoModel).filter_by(article_id=article_id, target_audience=target_audience).limit(1)
    cursor = await db_session.execute(stmt)
    return cursor.scalar_one_or_none()

