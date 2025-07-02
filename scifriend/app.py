import contextlib
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from scifriend.background_task.article_parse import register_article_parse_background_task
from scifriend.config.postgres_config import close_postgres_engines, init_postgres_engines
from scifriend.exception.handler import register_exception_handler
from scifriend.logger import init_logger
from scifriend.middleware import register_middlewares
from scifriend.router import register_routers


async def on_startup(app: FastAPI) -> None:
    """
    the startup function for the FastAPI app
    """
    # 初始化 postgres 引擎
    await init_postgres_engines()
    
    # 启动 background task：后台读取 article_parse_queue 表中的数据，并进行 article解析
    register_article_parse_background_task()


async def on_shutdown(app: FastAPI) -> None:
    """
    the shutdown function for the FastAPI app
    """
    await close_postgres_engines()


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    the lifespan of the FastAPI app
    :param app:
    :return:
    """
    await on_startup(app)
    yield
    await on_shutdown(app)


def create_application() -> FastAPI:
    """
    Create the FastAPI application
    :return:
    """
    app = FastAPI(
        title="🥳 SciFriend",
        version="0.1.0",
        default_response_class=ORJSONResponse,
        root_path="/sci-friend",
        lifespan=lifespan,
    )
    init_logger()
    register_middlewares(app)
    register_routers(app)
    register_exception_handler(app)
    return app
