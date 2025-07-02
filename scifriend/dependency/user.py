from typing import TypedDict

from fastapi import HTTPException, Header, status


def get_access_token(x_sf_token: str | None = Header(default=None)) -> str | None:
    """
    获取 access token

    :param x_sf_token: _description_, defaults to Header(default=None)
    :raises HTTPException: _description_
    :return: _description_
    """
    if x_sf_token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return x_sf_token



class BasicUserInfoFromHeader(TypedDict):
    uid: str
    username: str
    role: str


def get_user_from_header(
    x_sf_uid: str = Header(),
    x_sf_un: str = Header(),
    x_sf_role: str = Header()
) -> BasicUserInfoFromHeader:
    """
    从 Request Header 中获取出用户的基本信息
    :param x_sf_uid:
    :param x_sf_un:
    :param x_sf_role:
    :return:
    """
    return {
        "uid": x_sf_uid,
        "username": x_sf_un,
        "role": x_sf_role
    }