from enum import StrEnum
from typing import Set

from pydantic import Field
from pydantic_settings import BaseSettings


class AppProfileEnum(StrEnum):
    """
    the runtime environment of the app profile
    """
    dev = "dev"
    internal = "internal"
    prod = "prod"


class ServerSettings(BaseSettings):
    host: str = Field("127.0.0.1", alias="APP_HOST")
    port: int = Field(12100, alias="APP_PORT")
    workers: int = Field(1, alias="APP_WORKERS", description="Application 并行运行的数量")
    cors_allow_origins: Set[str] = Field(
        default_factory=set,
        alias="APP_CORS_ALLOW_ORIGINS",
        description="跨域设置，往往在部署环境下以环境变量的方式传入"
    )


class SfUserSettings(BaseSettings):
    """
    sf 用户系统的相关配置

    :param BaseSettings: _description_
    """
    jwt_secret_key: str = Field("a5299e1c7cdae76fb3012bf5ce990ede59312409f45e84d15b8dee7d18367c92", alias="SF_USER_JWT_SECRET_KEY", description="用户 JWT 加密的 secret key")
    jwt_algorithm: str = Field("HS256", alias="SF_USER_JWT_ALGO", description="用户 JWT 加密的算法")


class SciFriendDatabaseSettings(BaseSettings):
    host: str = Field("localhost", alias="SF_DB_HOST")
    port: int = Field(5432, alias="SF_DB_PORT")
    username: str = Field("postgres", alias="SF_DB_USERNAME")
    password: str = Field("postgres", alias="SF_DB_PASSWORD")
    database: str = Field("scifriend", alias="SF_DB_DATABASE")


class RabbitMQSettings(BaseSettings):
    host: str = Field("localhost", alias="SF_MQ_HOST")
    port: int = Field(5672, alias="SF_MQ_PORT")
    username: str = Field("admin", alias="SF_MQ_USERNAME")
    password: str = Field("bitnami", alias="SF_MQ_PASSWORD")
    content_gen_queue: str = Field("content_gen", alias="SF_MQ_CONTENT_GEN_QUEUE", description="内容生成队列的名称")


class ArticleParseSettings(BaseSettings):
    """
    the settings for the article parse
    """
    enable_parse_schedule: bool = Field(
        False, alias="SF_ENABLE_PARSE_SCHEDULE", description="是否开启 article parse 的调度"
    )
    agent_service_base: str = Field(
        "", alias="SF_ARTICLE_PARSE_AGENT_SERVICE_BASE", description="agent 服务的 base url"
    )
    schedule_interval: int = Field(
        17, alias="SF_ARTICLE_PARSE_SCHEDULE_INTERVAL", description="调度间隔，单位：min"
    )


class ElfAssistantSettings(BaseSettings):
    """
    elf assistant 的相关配置
    """
    openai_base_url: str = Field("", alias="SF_ELF_OPENAI_BASE_URL", description="elf assistant 的 OpenAI base url")
    openai_api_key: str = Field("", alias="SF_ELF_OPENAI_API_KEY", description="elf assistant 的 OpenAI api key")
    openai_model_name: str = Field("", alias="SF_ELF_OPENAI_MODEL_NAME", description="elf assistant 的 OpenAI model name")
    max_content_length: int = Field(5000, alias="SF_ELF_MAX_CONTENT_LENGTH", description="elf assistant 的 max content length")


# ⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙
# ⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙ Application Settings ⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙
# ⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙⚙
class ApplicationSettings(BaseSettings):
    """
    the settings object for the whole application
    """
    profile: AppProfileEnum = Field(
        default=AppProfileEnum.dev, alias="APP_PROFILE", description="APP 运行环境"
    )
    server: ServerSettings = Field(
        default_factory=ServerSettings, description="APP server 运行的相关参数"
    )
    sf_user: SfUserSettings = Field(
        default_factory=SfUserSettings, description="sf 用户系统的相关参数"
    )
    sf_db: SciFriendDatabaseSettings = Field(
        default_factory=SciFriendDatabaseSettings, description="SciFriend 数据库的相关参数"
    )
    mq: RabbitMQSettings = Field(
        default_factory=RabbitMQSettings, description="RabbitMQ 相关参数"
    )
    article_parse: ArticleParseSettings = Field(
        default_factory=ArticleParseSettings, description="article parse 的相关参数"
    )


# global settings singleton
# 所有需要读取 settings 的情况，都是直接 import 这个 object 即可
settings = ApplicationSettings()
