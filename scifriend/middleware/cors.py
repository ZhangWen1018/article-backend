from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from scifriend.config import settings


def register_cors_middleware(app: FastAPI) -> None:
    """
    Register CORS middleware.
    :param app:
    :return:
    """
    origins = ["http://localhost:5173", "http://localhost:5174"]
    if settings.server.cors_allow_origins:
        origins.extend(settings.server.cors_allow_origins)
    logger.info("Register CORS middleware: allowed-origins={}", origins)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Session-ID"]
    )
