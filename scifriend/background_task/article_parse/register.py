import asyncio

from .handler import article_parse_background_task_handler


_has_registered = False

def register_article_parse_background_task():
    """
    执行 article parse 的 background task
    该函数只需要在 application 启动时执行一次即可，他会创建 background task 并后台独立运行
    """
    global _has_registered
    if _has_registered:
        return
    _has_registered = True
    asyncio.create_task(article_parse_background_task_handler())
