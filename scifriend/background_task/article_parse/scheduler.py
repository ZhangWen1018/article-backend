import asyncio
from datetime import datetime, timedelta

from sqlalchemy import select, or_
import pika
import orjson
from loguru import logger

from scifriend.consts import SciArticleParseProcess
from scifriend.dependency import SciFriendDatabaseEngine
from scifriend.mapper_model.sf_db import SciArticleModel
from scifriend.mapper_func.sf_db import sci_article as sci_article_mapper
from scifriend.mapper_func.sf_db import learndo as learndo_mapper
from scifriend.config import settings
from scifriend.config.settings import AppProfileEnum

class ArticleParseTaskScheduler:
    """
    article parse 任务调度器
    """
    def __init__(self, db_engine: SciFriendDatabaseEngine, enable_parse_schedule: bool):
        self.has_async_init = False  # 是否已经执行过异步初始化
        
        self.db_engine = db_engine
        self.enable_parse_schedule = enable_parse_schedule
        self.sci_article_mapper = sci_article_mapper
        self.learndo_mapper = learndo_mapper
        self.mq_connection: pika.BlockingConnection | None = None
        self.mq_channel: pika.adapters.blocking_connection.BlockingChannel
    
    async def _init_scheduler(self):
        """
        执行一些异步初始化任务
        """
        if self.has_async_init:
            return
        # 创建 MQ channel
        if settings.profile != AppProfileEnum.dev:
            await asyncio.sleep(10)
        self._setup_mq()
        # 设置标记
        self.has_async_init = True
    
    def _setup_mq(self):
        """
        设置 MQ 连接
        """
        if self.mq_connection and self.mq_connection.is_open:
            return
        self.mq_connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=settings.mq.host,
                port=settings.mq.port,
                virtual_host="/",
                credentials=pika.PlainCredentials(settings.mq.username, settings.mq.password),
                heartbeat=600,
                blocked_connection_timeout=60,
            )
        )
        self.mq_channel = self.mq_connection.channel()
        self.mq_channel.queue_declare(queue=settings.mq.content_gen_queue, durable=True)  # 确保接收方队列存在
        logger.info("RabbitMQ connection established")
    
    def _ensure_mq_connection(self):
        """
        确保 MQ 连接有效
        """
        if self.mq_connection and self.mq_connection.is_open:
            return
        self._setup_mq()

    async def schedule_article_parse_task(self) -> SciArticleModel | None:
        """
        从 article_parse_queue 表中读取出一条记录，作为本轮要执行的解析任务
        返回结果为 None 时，代表没有可执行的解析任务
        """
        # 首先检查是否执行过异步初始化
        if not self.has_async_init:
            await self._init_scheduler()
        # do function
        async with self.db_engine.begin() as session:
            stmt = (
                select(SciArticleModel)
                .filter(SciArticleModel.parse_process != SciArticleParseProcess.CONTENT_GENERATED)
                .filter(SciArticleModel.error_code == 0)
                .filter(
                    or_(
                        SciArticleModel.enqueue_time.is_(None),
                        SciArticleModel.enqueue_time < (datetime.now() - timedelta(days=1))
                    )
                )
                .limit(1)
            )
            cursor = await session.execute(stmt)
            scheduled_task = cursor.scalar_one_or_none()
        return scheduled_task

    async def execute_article_parse_task(self, scheduled_task: SciArticleModel):
        """
        执行一个 article parse 的任务
        """
        # 确保 MQ 连接有效
        self._ensure_mq_connection()
        article_id = scheduled_task.id
        # 存入 MQ 中
        self._send_to_mq(scheduled_task)
        # 更新 enqueue time
        async with self.db_engine.begin() as session:
            sci_article = await self.sci_article_mapper.select_by_id(session, article_id)
            sci_article.enqueue_time = datetime.now()
            session.add(sci_article)
            await session.commit()
        return

    def _send_to_mq(self, scheduled_task: SciArticleModel):
        """
        将解析任务存入 MQ 中
        """
        msg_body = {
            "article_id": scheduled_task.id,
            "path_to_PDF": scheduled_task.paper_storage_path,
        }
        self.mq_channel.basic_publish(
            exchange="",
            routing_key=settings.mq.content_gen_queue,
            body=orjson.dumps(msg_body),
        )
        logger.info(f"send {scheduled_task.id} into MQ")
