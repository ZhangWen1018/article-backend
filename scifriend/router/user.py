from fastapi import APIRouter, Body, Depends, HTTPException, Header, status
from pydantic import BaseModel, Field

from scifriend.consts.user import UserRoleEnum
from scifriend.dependency.user import get_access_token, BasicUserInfoFromHeader, get_user_from_header
from scifriend.entity.user import UserCreate
from scifriend.service.user import UserService
from scifriend.response import R


router = APIRouter(prefix="/user", tags=["User"])

    
# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 用户注册
# ----------------------------------------------------------------------------------------------------------------------
# 在还未登录的时候，进行用户注册
# ----------------------------------------------------------------------------------------------------------------------
class UserSignInRequestBody(BaseModel):
    username: str = Field(description="用户名")
    password: str = Field(description="密码")
    screen_name: str = Field(description="显示在界面中的名称")
    role: UserRoleEnum = Field(description="用户的角色")


class UserSignInRespBody(BaseModel):
    success: bool = Field(default=True, description="是否创建成功")
    fail_reason: str = Field(default="", description="失败原因")
    uid: str = Field(default="", description="用户的唯一 ID")
    username: str = Field(default="", description="用户名")


@router.post("/user-sign-in", summary="用户注册")
async def user_sign_in(
    body: UserSignInRequestBody = Body(),
    user_service: UserService = Depends(),
) -> R[UserSignInRespBody]:
    user_create = UserCreate(
        uid="",
        username=body.username,
        password=body.password,
        screen_name=body.screen_name,
        role=body.role,
    )
    err_code, user_data = await user_service.create_user(user_create)
    if err_code == -1:
        return R.ok(UserSignInRespBody(success=False, fail_reason="用户名已存在"))
    return R.ok(UserSignInRespBody(uid=str(user_data['uid']), username=str(user_data['username'])))


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 用户登陆（通过密码）
# ----------------------------------------------------------------------------------------------------------------------
# 用户通过密码登录
# ----------------------------------------------------------------------------------------------------------------------
class UserLoginByPwdRequestBody(BaseModel):
    username: str = Field(description="用户名")
    password: str = Field(description="密码")


class UserLoginByPwdRespBody(BaseModel):
    success: bool = Field(default=True, description="是否登录成功")
    fail_reason: str = Field(default="", description="失败原因")
    username: str = Field(default="", description="用户名")
    uid: str = Field(default="", description="用户的唯一 ID")
    access_token: str = Field(default="", description="访问令牌")
    refresh_token: str = Field(default="", description="刷新令牌")


@router.post("/user-login-by-pwd", summary="用户登录")
async def user_login_by_pwd(
    body: UserLoginByPwdRequestBody = Body(),
    user_service: UserService = Depends(),
) -> R[UserLoginByPwdRespBody]:
    err_code, user_entity = await user_service.authenticate_user(body.username, body.password)
    if err_code == -1:
        return R.ok(UserLoginByPwdRespBody(success=False, fail_reason="用户名或密码错误"))
    if err_code == -2:
        return R.ok(UserLoginByPwdRespBody(success=False, fail_reason="用户被关闭，无法使用"))
    access_token = user_service.create_access_token(user_entity)
    refresh_token = user_service.create_refresh_token(user_entity)
    return R.ok(UserLoginByPwdRespBody(username=user_entity.username, uid=user_entity.uid, access_token=access_token, refresh_token=refresh_token))


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 用户刷新令牌
# ----------------------------------------------------------------------------------------------------------------------
# 用户基于 refresh_token 刷新 access_token
# ----------------------------------------------------------------------------------------------------------------------
class UserRefreshTokenRequestBody(BaseModel):
    refresh_token: str = Field(description="刷新令牌")
    

class UserRefreshTokenRespBody(BaseModel):
    access_token: str = Field(default="", description="访问令牌")


@router.post("/user-refresh-token", summary="用户刷新令牌")
async def user_refresh_token(
    body: UserRefreshTokenRequestBody = Body(),
    user_service: UserService = Depends(),
) -> R[UserRefreshTokenRespBody]:
    access_token = await user_service.refresh_access_token(body.refresh_token)
    return R.ok(UserRefreshTokenRespBody(access_token=access_token))



# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 获取个人信息
# ----------------------------------------------------------------------------------------------------------------------
# 获取当前登录用户的个人信息
# ----------------------------------------------------------------------------------------------------------------------
class GetPersonalInfoRespBody(BaseModel):
    uid: str = Field(default="", description="用户的唯一 ID")
    username: str = Field(default="", description="用户名")
    screen_name: str = Field(default="", description="显示在界面中的名称")
    role: UserRoleEnum = Field(default="", description="用户的角色")
    email: str | None = Field(default=None, description="邮箱")
    phone: str | None = Field(default=None, description="手机号")


@router.get("/personal-info", summary="获取个人信息")
async def get_personal_info(
    access_token: str = Depends(get_access_token),
    user_service: UserService = Depends(),
) -> R[GetPersonalInfoRespBody]:
    user_entity = await user_service.get_user_by_access_token(access_token)
    if user_entity is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return R.ok(GetPersonalInfoRespBody(uid=user_entity.uid, username=user_entity.username, screen_name=user_entity.screen_name, role=user_entity.role, email=user_entity.email, phone=user_entity.phone))



# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 修改个人密码
# ----------------------------------------------------------------------------------------------------------------------
# 修改个人密码
# ----------------------------------------------------------------------------------------------------------------------
class ModifyPersonalPasswordReqBody(BaseModel):
    old_password: str = Field(description="旧密码")
    new_password: str = Field(description="新密码")


class ModifyPersonalPasswordRespBody(BaseModel):
    success: bool = Field(default=True, description="是否修改成功")
    fail_reason: str = Field(default="", description="失败原因")


@router.post("/modify-personal-password", summary="修改密码")
async def modify_personal_password(
    access_token: str = Depends(get_access_token),
    body: ModifyPersonalPasswordReqBody = Body(),
    user_service: UserService = Depends(),
) -> R[ModifyPersonalPasswordRespBody]:
    err_code, err_msg = await user_service.modify_personal_password(access_token, body.old_password, body.new_password)
    if err_code < 0:
        return R.ok(ModifyPersonalPasswordRespBody(success=False, fail_reason=err_msg))
    return R.ok(ModifyPersonalPasswordRespBody(success=True))


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 检查 Request Headers 是否被 Gateway 修改
# ----------------------------------------------------------------------------------------------------------------------
# 读取 Header 中的 X-Sf-Un 字段获取 username
# ----------------------------------------------------------------------------------------------------------------------
@router.get("/whoami")
async def get_whoami(user_basic_info: BasicUserInfoFromHeader = Depends(get_user_from_header)):
    print(user_basic_info)
    return {"status": "OK"}
