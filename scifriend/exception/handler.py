from fastapi import FastAPI, Request
from fastapi.responses import ORJSONResponse
from loguru import logger
from starlette.exceptions import HTTPException as StarletteHTTPException

from scifriend.response.restful_model import R


def register_exception_handler(app: FastAPI):
    
    logger.info("Register exception handler: HTTPException")
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        """
        HTTPException 异常处理
        """
        resp_body = R(data=None, code=exc.status_code, msg=exc.detail)
        return ORJSONResponse(
            resp_body.model_dump_json(), 
            status_code=exc.status_code
        )
