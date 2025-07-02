from typing import List, Dict
from pydantic import BaseModel, Field


class SpiderUploadReqBody(BaseModel):
    article_type: str = Field(..., description="article 的类型，比如 article、preprint 等")
    article_src: str = Field(..., description="article 的来源，比如 arXiv、Nature 等")
    category_l1: str = Field(..., description="paper 的一级分类。None 表示未分类")
    category_l2: str | None = Field(..., description="paper 的二级分类。None 表示未分类")
    page_url: str | None = Field(..., description="paper 的页面 url，比如 arXiv 的 abs 页。None 代表未知")
    download_url: str | None = Field(..., description="paper 的下载 url，比如 arXiv 的 pdf 页。None 代表未知")
    doi: str = Field(..., description="paper 的 DOI，None 代表未知")
    publish_time: str | None = Field(..., description="paper 的发表日期，None 代表未知")
    article_metadata: dict = Field(default_factory=dict, description="paper 的元数据，以 kv 形式存储，比如 volume、issue 等")
    paper_format: str = Field(..., description="paper 的格式，比如 pdf、html 等")
    paper_size: float = Field(..., description="paper 的大小，单位为 MB")
    paper_storage_loc: int = Field(..., description="paper 的存储位置，比如本地文件夹、OSS 等")
    paper_storage_path: str = Field(..., description="paper 的存储路径")
    raw_title: str = Field(..., description="paper 的标题")
    raw_abstract: str | None = Field(..., description="paper 的摘要")
    raw_authors: List[str] | None = Field(..., description="paper 的作者列表")


class ContentGenBodyItem(BaseModel):
    title: str
    content: str

class ContentGenQuizItem(BaseModel):
    QType: int = 1
    Q: str
    QBody: Dict
    QAns: str

class ContentGenGlossaryItem(BaseModel):
    term: str
    term_def: str = Field(..., alias="def")


class ContentGenAgentUploadItem(BaseModel):
    article_id: int
    target_audience: int
    gen_title: str
    gen_summary: str
    gen_authors: List[str]
    gen_keywords: List[str]
    gen_banner: str
    gen_banner_description: str
    gen_img1: str
    gen_img1_description: str
    gen_img2: str
    gen_img2_description: str
    gen_body: List[ContentGenBodyItem]
    gen_glossary: List[ContentGenGlossaryItem]
    gen_quiz: List[ContentGenQuizItem]
