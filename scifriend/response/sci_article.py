from pydantic import BaseModel, Field
from typing import Sequence



class SciArticleInHomepage(BaseModel):
    article_id: int = Field(..., description="article id")
    title: str
    summary: str
    banner_image: str
    category: str


class SciArticleInDetailPage(BaseModel):
    """
    Learndo 详情页的详细信息
    """
    article_id: int = Field(..., description="article id")
    raw_title: str = Field(..., description="raw title")
    raw_authors: Sequence[str] = Field(..., description="raw authors")
    doi: str = Field(..., description="doi")
    category_l1: str = Field(..., description="category l1")
    category_l2: str = Field(..., description="category l2")
    gen_title: str = Field(..., description="gen title")
    gen_summary: str = Field(..., description="gen summary")
    gen_banner: str = Field(..., description="gen banner")
    gen_banner_description: str = Field(..., description="gen banner description")
    gen_img1: str = Field(..., description="gen img1")
    gen_img1_description: str = Field(..., description="gen img1 description")
    gen_img2: str = Field(..., description="gen img2")
    gen_img2_description: str = Field(..., description="gen img2 description")
    gen_body: Sequence[dict] = Field(..., description="gen body")
    gen_glossary: Sequence[dict] = Field(..., description="gen glossory")
    gen_quiz: Sequence[dict] = Field(..., description="gen quiz")
    upvote: int = Field(..., description="upvote")
    downvote: int = Field(..., description="downvote")
