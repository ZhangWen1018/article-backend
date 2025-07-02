from loguru import logger
from sqlalchemy import URL, Connection, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from scifriend.config import settings
from scifriend.mapper_model.sf_db import orm_models as scifiend_orm_models
from scifriend.mapper_model.sf_db.base import SciFriendSQLTableBase


class PostgresAsyncEngineConfig:
    def __init__(
        self, username: str, password: str, host: str, port: int, database: str
    ):
        engine_url = URL.create(
            "postgresql+asyncpg",
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
        )
        logger.info("Initializing Postgres Client: " + engine_url.render_as_string())
        self.postgres_engine = create_async_engine(engine_url)
        self.session_maker = async_sessionmaker(self.postgres_engine)


postgres_engine_config = PostgresAsyncEngineConfig(
    settings.sf_db.username,
    settings.sf_db.password,
    settings.sf_db.host,
    settings.sf_db.port,
    settings.sf_db.database,
)


def _create_tables(conn: Connection):
    """
    利用每个 table model 来从 DB 中初始化 table
    """
    # 读取一边 models，保证他们已经被 Python 解释器加载了
    for model in scifiend_orm_models:
        logger.info("Load model: `{}`", model.__name__)
    # 初始化各个 db tables
    metadata = SciFriendSQLTableBase.metadata
    tables = [table_model for _, table_model in metadata.tables.items()]
    metadata.create_all(bind=conn, tables=tables, checkfirst=True)


async def _create_initial_tuples() -> None:
    """
    初始化时调用，在 DB 中创建出所有需要一开始就插入的数据
    """
    pass


async def init_postgres_engines():
    """
    the startup function for the postgres engines
    """
    engine = postgres_engine_config.postgres_engine
    async with engine.begin() as conn:
        # 检查数据库是否存在
        try:
            await conn.execute(text("SELECT 1"))
        except IntegrityError:
            logger.error("Database `{}` does not exist", settings.sf_db.database)
            exit(1)
        logger.info("Database `{}` connect successfully", settings.sf_db.database)
        # 初始化各个 tables
        await conn.run_sync(_create_tables)


async def close_postgres_engines():
    """
    the shutdown function for the postgres engines
    """
    engine = postgres_engine_config.postgres_engine
    engine_url = engine.url.render_as_string()
    logger.info("Closing Postgres Client: " + engine_url)
    await engine.dispose()
