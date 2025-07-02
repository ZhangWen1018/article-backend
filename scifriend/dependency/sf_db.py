from sqlalchemy.ext.asyncio import AsyncSession

from scifriend.config.postgres_config import postgres_engine_config


class SciFriendDatabaseEngine:
    """
    用于生成 SciFriend 数据库的 session
    """
    def __init__(self):
        self.session_maker = postgres_engine_config.session_maker
    
    def begin(self) -> AsyncSession:
        """
        生成一个 session
        """
        return self.session_maker()
