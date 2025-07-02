from collections.abc import Sequence
from typing import Annotated, List
from loguru import logger

from fastapi import APIRouter, Depends, BackgroundTasks, Query, Body
from pydantic import BaseModel

from scifriend.background_task.article_parse.handler import store_parse_queue_background_task_handler
from scifriend.consts import LearnDoLevel
from scifriend.request import sci_article as req
from scifriend.request.sci_article import ContentGenAgentUploadItem
from scifriend.response import R, PageResp
from scifriend.response.sci_article import SciArticleInDetailPage, SciArticleInHomepage
from scifriend.service.sci_article import SciArticleService


router = APIRouter(prefix="/sci-article", tags=["Sci Article"])


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 爬虫上传爬取到的 paper
# ----------------------------------------------------------------------------------------------------------------------
# 爬虫将爬取到的 paper 元信息及文件路径等信息上传到该接口，该接口会将信息入库，并做后续的处理
# ----------------------------------------------------------------------------------------------------------------------
class _SpiderUploadRespBody(BaseModel):
    article_id: int = 0
    success: bool = True
    fail_reason: str | None = None


@router.post("/spider-upload", summary="爬虫上传 paper")
async def spider_upload_handler(
    body: req.SpiderUploadReqBody,
    sci_article_service: Annotated[SciArticleService, Depends()],
    background_tasks: BackgroundTasks,
) -> R[_SpiderUploadRespBody]:
    resp_body = _SpiderUploadRespBody()
    try:
        # 将 article 信息入库
        sci_article_model = await sci_article_service.upload_sci_article(body)
        resp_body.article_id = sci_article_model.id
        # 将 article parse 任务存入 article_parse_queue 表中
        background_tasks.add_task(store_parse_queue_background_task_handler, sci_article_service, sci_article_model)
    except Exception as e:
        resp_body.success = False
        resp_body.fail_reason = str(e)
        logger.error(e)
        return R.ok(data=resp_body)
    return R.ok(data=resp_body)


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 内容生成的 Agent 上传信息的接口
# ----------------------------------------------------------------------------------------------------------------------
@router.post("/content-gen-agent-upload", summary="内容生成 Agent 的上传接口")
async def content_gen_agent_upload_handler(
    body: Annotated[List[ContentGenAgentUploadItem], Body()],
    sci_article_service: Annotated[SciArticleService, Depends()],
) -> R[str]:
    await sci_article_service.upload_learndo_list(body)
    return R.ok(data="success")


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 首页查看 article list
# ----------------------------------------------------------------------------------------------------------------------
@router.get("/homepage-list", summary="首页查看 article list (deprecated)", deprecated=True)
async def get_homepage_list_handler(
    target_audience: Annotated[LearnDoLevel, Query()],
    page_num: Annotated[int, Query()],
    page_size: Annotated[int, Query()],
    sci_article_service: Annotated[SciArticleService, Depends()],
) -> R[Sequence[SciArticleInHomepage]]:
    result = await sci_article_service.get_homepage_list(page_num, page_size, target_audience)
    return R.ok(data=result)


@router.get("/learndo-list", summary="首页查看 article list")
async def get_learndo_list_handler(
    target_audience: Annotated[LearnDoLevel, Query()],
    page_num: Annotated[int, Query()],
    page_size: Annotated[int, Query()],
    sci_article_service: Annotated[SciArticleService, Depends()],
) -> R[PageResp[SciArticleInHomepage]]:
    result = await sci_article_service.get_homepage_learndo_list(page_num, page_size, target_audience)
    return R.ok(data=result)


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 查看一个 article 的详细信息，包括 article 数据以及经过 Agents 生成的 learndo 信息
# ----------------------------------------------------------------------------------------------------------------------
@router.get("/learndo-detail", summary="查看一个 learndo 的详细信息")
async def get_learndo_detail_handler(
    article_id: Annotated[int, Query()],
    target_audience: Annotated[LearnDoLevel, Query()],
    sci_article_service: Annotated[SciArticleService, Depends()],
) -> R[SciArticleInDetailPage]:
    learndo_detail = await sci_article_service.get_learndo_detail(article_id, target_audience)
    return R.ok(data=learndo_detail)
