from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from scifriend.mapper_model.sf_db.base import SciFriendSQLTableBase


class LearnDoModel(SciFriendSQLTableBase):
    __tablename__ = "sf_learndo"
    __table_args__ = {
        "comment": "article 学习表"
    }

    article_id: Mapped[int] = mapped_column(
        nullable=False, comment="article 的 id", primary_key=True,
    )
    add_time: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False, comment="添加这条数据库 tuple 的时间"
    )
    target_audience: Mapped[int | None] = mapped_column(
        default=None, nullable=True, primary_key=True, comment="本 article 的目标受众，None 代表未知, 1 初级，2 中级，3 高级"
    )
    gen_title: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="AI 生成的标题，None 代表尚未生成"
    )
    gen_abstract: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="AI 生成的摘要，None 代表尚未生成"
    )
    gen_summary: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="AI 生成的总结，用于引导性地向 user 进行解释这篇 paper，None 代表尚未生成"
    )
    gen_authors: Mapped[list[str] | None] = mapped_column(
        JSONB, default=None, nullable=True, comment="AI 生成的作者列表，None 代表尚未生成"
    )
    gen_keywords: Mapped[list[str] | None] = mapped_column(
        JSONB, default=None, nullable=True, comment="AI 生成的关键词列表，None 代表尚未生成"
    )
    gen_banner: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="AI 生成的 banner 图片的位置，None 代表尚未生成"
    )
    gen_banner_description: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="AI 生成的 banner 图片的描述，None 代表尚未生成"
    )
    gen_img1: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="图片 1 的地址"
    )
    gen_img1_description: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="图片 1 的描述"
    )
    gen_img2: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="图片 2 的地址"
    )
    gen_img2_description: Mapped[str | None] = mapped_column(
        default=None, nullable=True, comment="图片 2 的描述"
    )
    gen_body: Mapped[list[dict] | None] = mapped_column(
        JSONB, default=None, nullable=True, comment="AI 生成的 content 内容，None 代表尚未生成，每个元素是一个 dict，包含 title 和 content 两个字段"
    )
    gen_glossary: Mapped[list[dict] | None] = mapped_column(
        JSONB, default=None, nullable=True, comment="AI 生成的术语表，None 代表尚未生成，每个元素是一个 dict，包含 term 和 def 两个字段"
    )
    gen_quiz: Mapped[list[dict] | None] = mapped_column(
        JSONB, default=None, nullable=True, comment="AI 生成的 quiz 列表，None 代表尚未生成，每个元素是一个 dict，包含 Q、QType、QBody、QAns 字段，QType 指示了这一个题目的类型，QBody 是这个题目的内容, QAns 是题目的答案"
    )
    upvote: Mapped[int] = mapped_column(
        default=0, nullable=False, comment="点赞数"
    )
    downvote: Mapped[int] = mapped_column(
        default=0, nullable=False, comment="点踩数"
    )
    manual_comment: Mapped[str] = mapped_column(
        default="", nullable=True, comment="人工备注，用于内部人员自己看"
    )
    examine_status: Mapped[int] = mapped_column(
        nullable=False, default=0,comment="article 的审核状态。0: 待审核, 1: 审核通过, -1: 审核失败"
    )
    examine_fail_reason: Mapped[str] = mapped_column(
        default="", nullable=True, comment="article 审核失败的原因"
    )
