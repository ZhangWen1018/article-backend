from loguru import logger
import logging


class InterceptHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        level = logger.level(record.levelname).name
        logger_opt = logger.opt(depth=6, exception=record.exc_info)
        logger_opt.log(level, record.getMessage())


def init_logger() -> None:
    """
    修改 uvicorn 的 logger
    :return:
    """
    LOGGER_NAMES = ("uvicorn.asgi", "uvicorn.access", "uvicorn")

    logging.getLogger().handlers = [InterceptHandler()]
    for logger_name in LOGGER_NAMES:
        logging.getLogger(logger_name).handlers = [InterceptHandler()]
