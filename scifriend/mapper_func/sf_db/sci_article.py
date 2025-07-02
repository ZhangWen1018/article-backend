from typing import Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from scifriend.consts import SciArticleParseProcess
from scifriend.mapper_model.sf_db import SciArticleModel


async def select_by_id(
    db_session: AsyncSession, article_id: int
) -> SciArticleModel | None:
    stmt = select(SciArticleModel).filter_by(id=article_id).limit(1)
    cursor = await db_session.execute(stmt)
    return cursor.scalar_one_or_none()


async def select_top_hot(db_session: AsyncSession, offset: int, limit: int) -> Sequence[SciArticleModel]:
    """
    选择最热门的几个 articles
    :param db_session:
    :param offset:
    :param limit:
    :return:
    """
    stmt = (
        select(SciArticleModel)
        .filter_by(parse_process=SciArticleParseProcess.CONTENT_GENERATED)
        # .order_by(SciArticleModel.upvote.desc())
        .offset(offset)
        .limit(limit)
    )
    cursor = await db_session.execute(stmt)
    return cursor.scalars().all()


async def select_parsed_articles_count(db_session: AsyncSession) -> int:
    """
    查询所有已经解析完成的 articles 的总数
    :param db_session: _description_
    :return: _description_
    """
    stmt = (
        select(func.count())
        .select_from(SciArticleModel)
        .filter_by(parse_process=SciArticleParseProcess.CONTENT_GENERATED)
    )
    result = await db_session.execute(stmt)
    return result.scalar_one()
