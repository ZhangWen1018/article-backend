from datetime import datetime
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from scifriend.mapper_model.sf_db.base import SciFriendSQLTableBase


class SciArticleModel(SciFriendSQLTableBase):
    __tablename__ = "sf_sci_article"
    __table_args__ = {
        "comment": "学术论文表"
    }
    
    id: Mapped[int | None] = mapped_column(
        primary_key=True, autoincrement=True, comment="primary key"
    )
    error_code: Mapped[int] = mapped_column(
        default=0, nullable=False, comment="错误码，0 代表无错误"
    )
    paper_present: Mapped[bool] = mapped_column(
        nullable=False, comment="paper 电子版是否存在"
    )
    has_crawled: Mapped[bool] = mapped_column(
        nullable=False, default=False, comment="paper 是否被抓取过，指是否解析了原始页面的 metadata 信息并填充了如下内容"
    )
    parse_process: Mapped[int] = mapped_column(
        nullable=False, default=0, comment="paper 的解析状态。0: 未解析, 1: 已下载, 2: 已版式分析, 3: 已内容生成"
    )
    examine_person: Mapped[str] = mapped_column(
        default="", nullable=True, comment="article 审核人"
    )
    add_time: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False, comment="添加这条数据库 tuple 的时间"
    )
    article_type: Mapped[str] = mapped_column(
        default=None, nullable=True, comment="article 类型，比如 article、preprint 等，None 代表未知"
    )
    article_src: Mapped[str] = mapped_column(
        nullable=False, comment="article 来源，比如 arXiv、Nature 等"
    )
    category_l1: Mapped[str | None] = mapped_column(
        nullable=True, default="", comment="paper 的一级分类。None 表示未分类"
    )
    category_l2: Mapped[str | None] = mapped_column(
        nullable=True, default="", comment="paper 的二级分类。None 表示未分类"
    )
    page_url: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="paper 的页面 url，比如 arXiv 的 abs 页。None 代表未知"
    )
    download_url: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="paper 的下载 url，比如 arXiv 的 pdf 页。None 代表未知"
    )
    doi: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="paper 的 DOI，None 代表未知"
    )
    publish_time: Mapped[datetime | None] = mapped_column(
        default=None, nullable=True, comment="paper 的发表日期，None 代表未知"
    )
    article_metadata: Mapped[dict] = mapped_column(
        JSONB, nullable=False, comment="paper 的元数据，以 kv 形式存储，比如 volume、issue 等"
    )
    paper_format: Mapped[str] = mapped_column(
        nullable=False, comment="paper 的格式，比如 pdf、html 等"
    )
    paper_size: Mapped[float] = mapped_column(
        nullable=False, comment="paper 的大小，单位为 MB"
    )
    paper_storage_loc: Mapped[int] = mapped_column(
        nullable=False, comment="paper 的存储位置，比如本地文件夹、OSS 等"
    )
    paper_storage_path: Mapped[str] = mapped_column(
        nullable=False, comment="paper 的存储路径"
    )
    raw_title: Mapped[str] = mapped_column(
        nullable=False, comment="paper 的标题"
    )
    raw_abstract: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="paper 的摘要，None 代表未知"
    )
    raw_authors: Mapped[list[str] | None] = mapped_column(
        JSONB, default=None, nullable=False, comment="paper 的原始作者列表"
    )
    ld_elementary: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="适合 elementary 用户阅读的版本的 learndo 的 ID"
    )
    ld_middle: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="适合 middle 用户阅读的版本的 learndo 的 ID"
    )
    ld_high: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="适合 high 用户阅读的版本的 learndo 的 ID"
    )
    upvote: Mapped[int] = mapped_column(
        default=0, nullable=False, comment="点赞数"
    )
    downvote: Mapped[int] = mapped_column(
        default=0, nullable=False, comment="点踩数"
    )
    enqueue_time: Mapped[datetime | None] = mapped_column(
        default=None, nullable=True, comment="paper 被 enqueue 的时间，None 代表未被 enqueue"
    )
