from fastapi import FastAPI

from .cors import register_cors_middleware


def register_middlewares(app: FastAPI):
    """
    the function to register all the middlewares to the FastAPI app
    """
    register_cors_middleware(app)
