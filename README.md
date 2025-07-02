# SciFriend

$$\color{red}{\textbf{非开源项目}}$$

将科研前沿的论文以通俗易懂的形式为青少年做科普

---

## 🌟 Features

- 论文自动爬取，包括 Nature、Science 等
- 文档版式处理及内容解析
- 论文的目标学生分级
- 论文的通俗化解读

## 🛠️ Requirements

- [uv](https://github.com/astral-sh/uv) 用于管理 Python 项目
- [FastAPI](https://fastapi.tiangolo.com/) 用于做后端开发
- PostgreSQL 用于数据存储

## ⚡ Quick Start

> 注意：`docker-compose` 命令也可以使用 `docker compose` 命令替代。比如 `docker-compose up -d` 可以替换为 `docker compose up -d`。

### 1）安装 pipx 和 uv

pipx 是用于安装全局可执行 Python Application 的工具，安装如下：

> refer: [https://pipx.pypa.io/stable/](https://pipx.pypa.io/stable/)

```bash
python3 -m pip install --user pipx
python3 -m pipx ensurepath
```

uv 是使用 Rust 编写的 Python 项目现代化管理工具：

> refer: [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)

```bash
pipx install uv
```

### 2）安装 Database 和 MQ

PostgreSQL 是一款关系型数据库，本地开发模式下可以使用 Docker 运行。

在本地开发环境下，首先安装 [docker desktop](https://docs.docker.com/get-started/get-docker/)，安装成功后通过如下命令检查是否可以使用 docker：

```bash
docker info
```

然后创建一个专用于本项目的 docker network：

```bash
docker network create dev
```

创建一个 docker volume 用于持久化 database 的数据：

```bash
docker volume create dev-postgres-data

docker volume create dev-rabbitmq-data
```

启动 postgres 容器：

```bash
cd local-dev/docker-env/dev-postgres

docker-compose up -d
```

这样就成功在本地运行了一个 postgres 数据库服务。接下来再从 postgres 容器中创建本项目的 database：

```bash
docker exec -it dev-postgres bash

createdb -U postgres scifriend
```

PostgreSQL 就这样创建好了。

然后启动 rabbitmq 容器：

```bash

# 首先进入到 `local-dev/docker-env/dev-rabbitmq` 目录下

docker-compose up -d
```

这样就成功在本地运行了一个 rabbitmq 服务。

### 3）启动 Python 项目

使用 uv 下载相关依赖，并运行：

```bash
cd scifriend

uv sync

uv run main.py
```

到这里，本地就完成了后端的启动。如果只是为了本地调试的话，到这里就 OK 了。

### 4）启动 milvus

milvus 是一款开源的向量数据库，本地开发模式下可以使用 Docker 运行。

首先创建相关的数据 volume：

```bash
docker volume create dev-milvus-etcd-data
docker volume create dev-milvus-minio-data
docker volume create dev-milvus-standalone-data
```

然后进入到 `local-dev/docker-env/dev-milvus` 目录下，准备启动 docker：

```bash
docker compose up -d
```

至此，milvus 就启动好了。

## 🚀 Deployment

### 1）构建 Docker Image

```bash
cd scifriend

bash docker-build.sh
```

### 2）运行 Docker Container

（仅在首次部署时）创建集群的 networks 和 database 的 volume：

```bash
docker network create platform-net

docker volume create sf-db-data
```

在项目根目录的 compose 目录下运行如下命令：

```bash
docker-compose up -d
```

> 如需重启，请：
>
> - `docker-compose down` 停止所有容器
> - `docker-compose up -d` 重新启动所有容器

## 📝 子程序：数据录入程序

该程序使用 streamlit 构建了用户界面，方便录入原始论文数据。

数据录入程序的入口是 `scifriend/sub_apps/article_upload_app/main.py`，运行命令：

```bash
cd scifriend

bash run_article_upload_app.sh
```

## 🏗️ 如何增加 pip 依赖？

项目使用 uv 管理 Python 第三方库的依赖

```bash
uv add <package_name>
```

比如 `uv add numpy` 会自动在 `pyproject.toml` 中增加 `numpy` 的依赖，并安装。

> 千万不要手动修改 `pyproject.toml` 文件，否则可能会导致依赖安装失败。也不要仅仅本地 `pip install` 安装，否则会该依赖不会被项目记录，使得无法在部署环境下完成依赖库的完整安装。
