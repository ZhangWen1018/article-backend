import sys
import os
import pathlib
from datetime import datetime

import requests
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(pathlib.Path(os.path.dirname(__file__)).parent.parent.parent))

from scifriend.request.sci_article import SpiderUploadReqBody
from scifriend.config.settings import settings

st.set_page_config(
    page_title="SciArticle 数据录入",
    page_icon=":material/article:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.title("SciArticle 数据录入程序")

st.write("录入原始论文相关数据进入数据库")

# ----------------------------------------------------------------------------------------------------------------------
# 录入原始论文相关数据进入数据库
# ----------------------------------------------------------------------------------------------------------------------

paper_storage_loc_map = {
    "本地": 0,
    "OSS": 1
}

# 创建表单
with st.form("sci_article_form"):
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        article_type = st.selectbox("article 类型", options=["article", "preprint"])
    with col2:
        article_src = st.selectbox("article 来源", options=["Nature", "Science", "arXiv"])
    with col3:
        category_l1 = st.text_input("一级分类", "")
    with col4:
        category_l2 = st.text_input("二级分类", "")
    col1, col2 = st.columns(2)
    with col1:
        page_url = st.text_input("页面 URL", "")
    with col2:
        download_url = st.text_input("下载 URL", "")
    col1, col2 = st.columns([2, 1])
    with col1:
        doi = st.text_input("doi", "")
    with col2:
        publish_time = st.date_input("发表日期", datetime.now())
    article_metadata_num = st.number_input("元数据数量（比如 volume、issue 等，**暂时可以跳过**）", min_value=0, step=1)
    article_metadata = {}
    for i in range(article_metadata_num):
        metadata_key = st.text_input(f"元数据 {i+1} 的 key", key=f"article_metadata_key_{i}")
        metadata_value = st.text_input(f"元数据 {i+1} 的 value", key=f"article_metadata_value_{i}")
        article_metadata[metadata_key] = metadata_value
    col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
    with col1:
        paper_format = st.selectbox("论文文件的格式", options=["pdf", "html"])
    with col2:
        paper_size = st.number_input("文件大小 (MB)", min_value=0.0, step=1.0, format="%.2f")
    with col3:
        paper_storage_loc_choosed = st.selectbox("存储位置", options=paper_storage_loc_map.keys())
        paper_storage_loc = paper_storage_loc_map[paper_storage_loc_choosed]
    with col4:
        paper_storage_path = st.text_input("存储路径", "")
    raw_title = st.text_input("论文标题", "")
    raw_abstract = st.text_area("论文摘要", "")
    raw_authors_string = st.text_area("论文作者列表（以英文逗号分隔）", "")
    raw_authors = [author.strip() for author in raw_authors_string.split(",")]

    # 提交按钮
    submitted = st.form_submit_button("提交")

    if submitted:
        req_body = SpiderUploadReqBody(
            article_type=article_type,
            article_src=article_src,
            category_l1=category_l1,
            category_l2=category_l2,
            page_url=page_url,
            download_url=download_url,
            doi=doi,
            publish_time=publish_time.strftime(r"%Y-%m-%d"),
            article_metadata=article_metadata,
            paper_format=paper_format,
            paper_size=paper_size,
            paper_storage_loc=paper_storage_loc,
            paper_storage_path=paper_storage_path,
            raw_title=raw_title,
            raw_abstract=raw_abstract,
            raw_authors=raw_authors,
        )
        print(f"recv one record: {raw_title}")
        resp = requests.post("http://127.0.0.1:12100/sci-friend/sci-article/spider-upload", json=req_body.model_dump())
        if resp.status_code == 200 and resp.json()["code"] == 0 and resp.json()["data"]["success"]:
            st.success("提交成功")
        else:
            st.error(f"提交失败: {resp.json()["data"]["fail_reason"]}")


# ----------------------------------------------------------------------------------------------------------------------
# 查看数据库结果
# ----------------------------------------------------------------------------------------------------------------------
st.write("## 数据库查询")

st.write("如果想看一下已经录入的数据，可以根target_audience据论文的 title 进行模糊查询")

# 创建数据库连接
db_uri = f"postgresql+psycopg2://{settings.sf_db.username}:{settings.sf_db.password}@{settings.sf_db.host}:{settings.sf_db.port}/{settings.sf_db.database}"
engine = create_engine(db_uri)
Session = sessionmaker(bind=engine)

# 显示查询输入框
query_title = st.text_input("根据标题进行模糊查询：（输入完成后按回车键）", "")
if query_title:
    # 注意，这里存在 SQL 注入风险，不要用于外网环境
    query_sql = "SELECT * FROM sf_sci_article WHERE raw_title LIKE %s"
    df = pd.read_sql(query_sql, engine, params=(f"%{query_title}%",))
    st.dataframe(df)


# ----------------------------------------------------------------------------------------------------------------------
# 删除数据
# ----------------------------------------------------------------------------------------------------------------------

st.write("## 删除录入数据")

st.write("如果想删除数据，可以根据 article 的 id 进行删除，即查询结果中的 `id` 字段")

# 显示删除输入框
delete_id = st.text_input("根据 id 删除已录入的数据：（输入完成后按回车键）", "")
if delete_id:
    delete_sql1 = text("DELETE FROM sf_sci_article WHERE id = :id")
    delete_sql2 = text("DELETE FROM sf_article_parse_queue WHERE article_id = :id")
    args = {"id": delete_id}
    session = Session()
    try:
        session.execute(delete_sql1, args)
        session.execute(delete_sql2, args)
        session.commit()
        st.success("删除成功")
    except Exception as e:
        st.error(f"删除失败: {e}")
        session.rollback()
    finally:
        session.close()


# ----------------------------------------------------------------------------------------------------------------------
# 下发任务进入队列
# ----------------------------------------------------------------------------------------------------------------------
st.write("## 下发任务进入队列")

st.write("将一个已录入的论文重新放入下发任务队列中")

task_article_id = st.text_input("根据 article id 下发任务进入队列：（输入完成后按回车键）", "")
if task_article_id:
    insert_task_sql = text("INSERT INTO sf_article_parse_queue (add_time, article_id, priority) VALUES (NOW(), :aid, 1)")
    args = {
        "aid": task_article_id
    }
    session = Session()
    try:
        session.execute(insert_task_sql, args)
        session.commit()
        st.success(f"加入任务成功: article id {task_article_id}")
    except Exception as e:
        st.error(f"加入失败：{e}")
        session.rollback()
    finally:
        session.close()
