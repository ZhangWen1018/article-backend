from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column

from scifriend.mapper_model.sf_db.base import SciFriendSQLTableBase


class ArticleParseQueueModel(SciFriendSQLTableBase):
    __tablename__ = "sf_article_parse_queue"
    __table_args__ = {
        "comment": "article 解析队列"
    }
    
    id: Mapped[int | None] = mapped_column(
        primary_key=True, autoincrement=True, comment="primary key"
    )
    add_time: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False, comment="添加这条数据库 tuple 的时间"
    )
    article_id: Mapped[int] = mapped_column(
        nullable=False, comment="article 的 id"
    )
    priority: Mapped[int] = mapped_column(
        default=1,nullable=False, comment="文章解析的优先级，范围 0~5，数字越高代表优先级越高，无特殊情况下均为 1"
    )
