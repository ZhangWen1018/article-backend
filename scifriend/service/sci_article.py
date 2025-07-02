from typing import Annotated, List
from fastapi import Depends
import pandas as pd

from scifriend.consts.sci_article import LearnDoLevel, SciArticleParseProcess
from scifriend.dependency import SciFriendDatabaseEngine
from scifriend.mapper_model.sf_db import SciArticleModel, ArticleParseQueueModel, LearnDoModel
from scifriend.mapper_func.sf_db import sci_article as sci_article_mapper
from scifriend.mapper_func.sf_db import learndo as learndo_mapper
from scifriend.request.sci_article import SpiderUploadReqBody, ContentGenAgentUploadItem
from scifriend.response.restful_model import PageResp
from scifriend.response.sci_article import SciArticleInDetailPage, SciArticleInHomepage


class SciArticleService:
    
    def __init__(
        self,
        db_engine: Annotated[SciFriendDatabaseEngine, Depends()]
    ):
        self.db_engine = db_engine
        self.sci_article_mapper = sci_article_mapper
        self.learndo_mapper = learndo_mapper
    
    async def upload_sci_article(self, upload_body: SpiderUploadReqBody) -> SciArticleModel:
        # 解析 publish time
        publish_time = None
        if upload_body.publish_time:
            try:
                publish_time = pd.to_datetime(upload_body.publish_time).to_pydatetime()
            except Exception:
                pass
        # 构造 mapper model
        sci_article_model = SciArticleModel(
            id=None,
            error_code=0,
            paper_present=True,
            has_crawled=True,
            parse_process=0,
            examine_person="",
            article_type=upload_body.article_type,
            article_src=upload_body.article_src,
            category_l1=upload_body.category_l1,
            category_l2=upload_body.category_l2,
            page_url=upload_body.page_url,
            download_url=upload_body.download_url,
            doi=upload_body.doi,
            publish_time=publish_time,
            article_metadata=upload_body.article_metadata,
            paper_format=upload_body.paper_format,
            paper_size=upload_body.paper_size,
            paper_storage_loc=upload_body.paper_storage_loc,
            paper_storage_path=upload_body.paper_storage_path,
            raw_title=upload_body.raw_title,
            raw_abstract=upload_body.raw_abstract,
            raw_authors=upload_body.raw_authors,
            ld_elementary=None,
            ld_middle=None,
            ld_high=None,
            upvote=0,
            downvote=0,
        )
        # 保存到数据库
        async with self.db_engine.begin() as session:
            session.add(sci_article_model)
            await session.commit()
            await session.refresh(sci_article_model)
        return sci_article_model

    async def upload_learndo_list(self, upload_list: List[ContentGenAgentUploadItem]) -> None:
        """
        上传 Agent 生成的 LearnDo
        :param upload_list:
        :return:
        """
        if not upload_list:
            return
        learndo_list: List[LearnDoModel] = []
        for item in upload_list:
            learndo_model = LearnDoModel(
                article_id=item.article_id,
                target_audience=item.target_audience,
                gen_title=item.gen_title,
                gen_abstract="",
                gen_summary=item.gen_summary,
                gen_authors=item.gen_authors,
                gen_keywords=item.gen_keywords,
                gen_banner=item.gen_banner,
                gen_banner_description=item.gen_banner_description,
                gen_img1=item.gen_img1,
                gen_img1_description=item.gen_img1_description,
                gen_img2=item.gen_img2,
                gen_img2_description=item.gen_img2_description,
                gen_body=[body_item.model_dump() for body_item in item.gen_body],
                gen_glossary=[g_item.model_dump(by_alias=True) for g_item in item.gen_glossary],
                gen_quiz=[quiz_item.model_dump() for quiz_item in item.gen_quiz],
                upvote=0,
                downvote=0,
                manual_comment="",
                examine_status=1,
                examine_fail_reason="",
            )
            learndo_list.append(learndo_model)
        async with self.db_engine.begin() as session:
            # 加入 learndo
            for learndo_model in learndo_list:
                session.add(learndo_model)
            # 标记 article 的 parse_process 为 finish
            sci_article_model = await self.sci_article_mapper.select_by_id(session, learndo_list[0].article_id)
            sci_article_model.parse_process = SciArticleParseProcess.CONTENT_GENERATED
            session.add(sci_article_model)
            await session.commit()
        return


    async def store_parse_queue(self, sci_article_model: SciArticleModel):
        """
        将一个 article parse 的任务存入 article_parse_queue 表中
        """
        article_parse_queue_model = ArticleParseQueueModel(
            id=None,
            article_id=sci_article_model.id,
            priority=1,
        )
        async with self.db_engine.begin() as session:
            session.add(article_parse_queue_model)
            await session.commit()

    async def get_homepage_list(self, page_num: int, page_size: int, target_audience: LearnDoLevel) -> List[SciArticleInHomepage]:
        """获取首页的 learndo 列表"""
        offset = (page_num - 1) * page_size
        async with self.db_engine.begin() as session:
            article_list = await self.sci_article_mapper.select_top_hot(session, offset, page_size)
            article_ids = [t.id for t in article_list]
            learndo_list = await self.learndo_mapper.bucket_select_by_article_and_audience(session, article_ids, target_audience)
        article_map = {t.id: t for t in article_list}
        result = [
            SciArticleInHomepage(article_id=learndo.article_id, title=learndo.gen_title, summary=learndo.gen_summary, banner_image=learndo.gen_banner, category=article_map[learndo.article_id].category_l1)
            for learndo in learndo_list
        ]
        return result
    
    async def get_homepage_learndo_list(self, page_num: int, page_size: int, target_audience: LearnDoLevel) -> PageResp[SciArticleInHomepage]:
        """获取首页的 learndo 列表"""
        offset = (page_num - 1) * page_size
        async with self.db_engine.begin() as session:
            article_list = await self.sci_article_mapper.select_top_hot(session, offset, page_size)
            article_ids = [t.id for t in article_list]
            learndo_list = await self.learndo_mapper.bucket_select_by_article_and_audience(session, article_ids, target_audience)
            total_count = await self.sci_article_mapper.select_parsed_articles_count(session)
        article_map = {t.id: t for t in article_list}
        result = [
            SciArticleInHomepage(article_id=learndo.article_id, title=learndo.gen_title, summary=learndo.gen_summary, banner_image=learndo.gen_banner, category=article_map[learndo.article_id].category_l1)
            for learndo in learndo_list
        ]
        return PageResp(list=result, total=total_count)

    async def get_learndo_detail(self, article_id: int, target_audience: LearnDoLevel) -> SciArticleInDetailPage:
        """获取 learndo 的详细信息"""
        async with self.db_engine.begin() as session:
            sci_article = await self.sci_article_mapper.select_by_id(session, article_id)
            learndo = await self.learndo_mapper.select_by_article_and_audience(session, article_id, target_audience)
        return SciArticleInDetailPage(
            article_id=sci_article.id,
            raw_title=sci_article.raw_title,
            raw_authors=sci_article.raw_authors,
            doi=sci_article.doi,
            category_l1=sci_article.category_l1,
            category_l2=sci_article.category_l2,
            gen_title=learndo.gen_title,
            gen_summary=learndo.gen_summary,
            gen_banner=learndo.gen_banner,
            gen_banner_description=learndo.gen_banner_description,
            gen_img1=learndo.gen_img1,
            gen_img1_description=learndo.gen_img1_description,
            gen_img2=learndo.gen_img2,
            gen_img2_description=learndo.gen_img2_description,
            gen_body=learndo.gen_body,
            gen_glossary=learndo.gen_glossary,
            gen_quiz=learndo.gen_quiz,
            upvote=sci_article.upvote,
            downvote=sci_article.downvote,
        )