from fastapi import FastAPI
from loguru import logger

from .health_check import router as health_check_router
from .sci_article import router as sci_article_router
from .user import router as user_router
from .elf_assistant import router as elf_assistant_router
from .elf_audio import router as elf_audio_router


def register_routers(app: FastAPI) -> None:
    """
    the function to register all the routers to the FastAPI app
    """
    logger.info("Registering routers")
    # health check
    app.include_router(health_check_router)
    # sci article
    app.include_router(sci_article_router)
    # user router
    app.include_router(user_router)
    # elf assistant
    app.include_router(elf_assistant_router)
    # elf audio
    app.include_router(elf_audio_router)
