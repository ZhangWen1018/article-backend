from .sci_article import SciArticleModel
from .learndo import LearnDoModel
from .article_parse_queue import ArticleParseQueueModel
from .sf_user import UserModel


# 所有 ORM models，用于遍历做 table 创建
orm_models = [
    SciArticleModel,
    LearnDoModel,
    ArticleParseQueueModel,
    UserModel,
]


__all__ = ["orm_models", "SciArticleModel", "LearnDoModel", "ArticleParseQueueModel", "UserModel"]
