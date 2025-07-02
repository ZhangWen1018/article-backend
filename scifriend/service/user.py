from datetime import datetime, timedelta, timezone
from typing import Annotated, Tuple, Union
import uuid

from fastapi import Depends, HTTPException, status
from passlib.context import CryptContext
import jwt
from pydantic import ValidationError

from scifriend.config import settings
from scifriend.dependency.sf_db import SciFriendDatabaseEngine
from scifriend.entity.jwt_token import AccessTokenPayload, RefreshTokenPayload
from scifriend.entity.user import UserCreate, UserEntity
from scifriend.mapper_model.sf_db.sf_user import UserModel
from scifriend.mapper_func.sf_db import sf_user as sf_user_mapper


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# token 校验异常时的 exception
credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


class UserService:
    def __init__(
        self,
        db_engine: Annotated[SciFriendDatabaseEngine, Depends()]
    ):
        self.db_engine = db_engine
        self.user_mapper = sf_user_mapper

    @staticmethod
    def _create_uid() -> str:
        """
        创建出用户的唯一 uid
        """
        return str(uuid.uuid1().hex)

    @staticmethod
    def _hash_password(password: str) -> str:
        """
        对密码进行 hash 加密

        :param password: _description_
        :return: _description_
        """
        return pwd_context.hash(password)

    @staticmethod
    def _verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        验证密码
        """
        return pwd_context.verify(plain_password, hashed_password)

    def _convert_user_create_to_user_model(self, user_create: UserCreate) -> UserModel:
        """
        将 UserCreate 转换为 UserModel

        :param user_create: _description_
        :return: _description_
        """
        return UserModel(
            uid=self._create_uid(),
            hashed_password=self._hash_password(user_create.password),
            username=user_create.username,
            screen_name=user_create.screen_name,
            role=user_create.role,
        )
    
    @staticmethod
    def _create_jwt_token(token_payload: Union[AccessTokenPayload, RefreshTokenPayload]) -> str:
        """
        创建 JWT 令牌
        """
        payload = token_payload.model_dump()
        encoded_jwt = jwt.encode(payload, settings.sf_user.jwt_secret_key, algorithm=settings.sf_user.jwt_algorithm)
        return encoded_jwt

    @staticmethod
    def _decode_jwt_payload(token: str) -> Union[AccessTokenPayload, RefreshTokenPayload] | None:
        """
        解码 JWT 令牌
        """
        try:
            payload = jwt.decode(token, settings.sf_user.jwt_secret_key, algorithms=[settings.sf_user.jwt_algorithm])
        except jwt.InvalidTokenError:
            return None
        decode_result = None
        try:
            if payload.get("sf_token") == "access":
                decode_result = AccessTokenPayload.model_validate(payload)
            elif payload.get("sf_token") == "refresh":
                decode_result = RefreshTokenPayload.model_validate(payload)
        except ValidationError:
            return None
        return decode_result

    async def create_user(self, user_create: UserCreate) -> Tuple[int, dict  | None]:
        """
        创建用户
        返回值：
            0 表示创建成功
            -1 表示 username 重复
        
        :param user_create: _description_
        :return: _description_
        """
        user_create.uid = self._create_uid()
        async with self.db_engine.begin() as session:
            # 首先检查 username 是否重复
            user_model_exist = await self.user_mapper.select_by_username(session, user_create.username)
            if user_model_exist:
                return -1, None
            # 然后创建用户
            user_model = self._convert_user_create_to_user_model(user_create)
            user_data = {
                "uid": user_model.uid,
                "username": user_model.username
                # 添加其他需要返回的字段
            }
            session.add(user_model)
            await session.commit()
        return 0, user_data

    async def authenticate_user(self, username: str, password: str) -> Tuple[int, UserEntity | None]:
        """
        验证用户密码
        
        返回值：
            0 表示验证成功
            -1 表示验证失败
            -2 表示用户被关闭
        """
        async with self.db_engine.begin() as session:
            user_model = await self.user_mapper.select_by_username(session, username)
            if user_model is None:
                return -1, None
            if user_model.disabled:
                return -2, None
            if not self._verify_password(password, user_model.hashed_password):
                return -1, None
        return 0, user_model.to_entity()

    def create_access_token(self, user: UserEntity) -> str:
        """
        创建访问令牌
        """
        payload = AccessTokenPayload(
            sub=user.uid,
            exp=datetime.now(timezone.utc) + timedelta(minutes=20),
            sf_token="access",
            sf_un=user.username,
            sf_role=user.role,
        )
        return self._create_jwt_token(payload)
    
    def create_refresh_token(self, user: UserEntity) -> str:
        """
        创建刷新令牌
        """
        payload = RefreshTokenPayload(
            sub=user.uid,
            exp=datetime.now(timezone.utc) + timedelta(days=30),
            sf_token="refresh",
        )
        return self._create_jwt_token(payload)
    
    async def refresh_access_token(self, refresh_token: str) -> str:
        """
        基于 refresh token 重新生成 access token
        
        当 refresh token 存在问题时，则抛出 HTTPException(401) 异常

        :param refresh_token: _description_
        :return: _description_
        """
        payload = self._decode_jwt_payload(refresh_token)
        if payload is None:
            raise credentials_exception
        if not payload.sub or payload.sf_token != "refresh" or payload.exp < datetime.now(timezone.utc):
                raise credentials_exception
        async with self.db_engine.begin() as session:
            user_model = await self.user_mapper.select_by_uid(session, payload.sub)
        if user_model is None or user_model.disabled:
            raise credentials_exception
        access_token = self.create_access_token(user_model.to_entity())
        return access_token

    async def get_user_by_access_token(self, access_token: str) -> UserEntity | None:
        """
        基于 access token 获取用户信息

        当 access token 存在问题时，则返回 None
        """
        payload = self._decode_jwt_payload(access_token)
        if payload is None:
            return None
        async with self.db_engine.begin() as session:
            user_model = await self.user_mapper.select_by_uid(session, payload.sub)
        if user_model is None or user_model.disabled:
            return None
        return user_model.to_entity()

    async def modify_personal_password(self, access_token: str, old_password: str, new_password: str) -> Tuple[int, str]:
        """
        修改个人密码
        """
        payload = self._decode_jwt_payload(access_token)
        if payload is None:
            return -1, "无效的 access token"
        async with self.db_engine.begin() as session:
            user_model = await self.user_mapper.select_by_uid(session, payload.sub)
            if user_model is None or user_model.disabled:
                return -1, "用户不存在或已关闭"
            if not self._verify_password(old_password, user_model.hashed_password):
                return -1, "旧密码错误"
            user_model.hashed_password = self._hash_password(new_password)
            session.add(user_model)
            await session.commit()
        return 0, "密码修改成功"
