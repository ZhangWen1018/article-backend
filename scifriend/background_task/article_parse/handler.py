import asyncio

from scifriend.background_task.article_parse.scheduler import ArticleParseTaskScheduler
from scifriend.config import settings
from scifriend.dependency import SciFriendDatabaseEngine
from scifriend.mapper_model.sf_db import SciArticleModel
from scifriend.service.sci_article import SciArticleService



async def store_parse_queue_background_task_handler(
    sci_article_service: SciArticleService,
    sci_article_model: SciArticleModel,
):
    """
    将一个 article parse 的任务存入 article_parse_queue 表中
    """
    await sci_article_service.store_parse_queue(sci_article_model)


_scheduler = ArticleParseTaskScheduler(
    SciFriendDatabaseEngine(),
    settings.article_parse.enable_parse_schedule
)


async def article_parse_background_task_handler():
    """
    从 article_parse_queue 表中读取出一条记录，并调用 Agent 进行 article 解析
    """
    global _scheduler
    while True:
        # 检查是否需要进行 schedule
        if not _scheduler.enable_parse_schedule:
            await asyncio.sleep(30)
            continue
        # schedule 出一个需要进行 parse 的 task
        scheduled_task = await _scheduler.schedule_article_parse_task()
        if scheduled_task is None:
            await asyncio.sleep(10)
            continue
        # 执行这个 parse task
        await _scheduler.execute_article_parse_task(scheduled_task)
        await asyncio.sleep(settings.article_parse.schedule_interval * 60)
