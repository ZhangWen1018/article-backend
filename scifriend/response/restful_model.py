"""
统一接口响应格式
"""
from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, Sequence


T = TypeVar("T")


class R(BaseModel, Generic[T]):
    """
    RESTful 风格的数据模型，所有 response 统一采用改模型

    Examples
    --------
    >>> from fastapi import FastAPI
    >>> from typing import Dict
    >>> app = FastAPI()
    >>>
    >>> @app.get('/test/', response_model=R[Dict])
    >>> def view_func():
    >>>     ...
    """

    data: Optional[T] = Field(..., description="响应数据部分")
    code: int = Field(..., description="状态码")
    msg: str = Field(..., description="当错误时，前段需要显示这段 message 作为对用户的提示")

    @staticmethod
    def ok(data: T) -> "R[T]":
        return R(data=data, code=200, msg="SUCCESS")

    @staticmethod
    def error(status_code: int, status_message: str, data: T | None = None) -> "R[T]":
        return R(data=data, code=status_code, msg=status_message)


class PageResp(BaseModel, Generic[T]):
    """
    获取分页数据时的响应格式
    :param BaseModel: _description_
    """
    list: Sequence[T] = Field(..., description="数据列表")
    total: int = Field(..., description="数据总数")
