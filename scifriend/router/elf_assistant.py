from fastapi import APIRouter, Body, Depends
from openai import AsyncOpenAI
from pydantic import BaseModel

from scifriend.dependency.elf_assistant_openai_client import get_elf_openai_client
from scifriend.entity.elf_assistant import ChatHistory
from scifriend.response import R


router = APIRouter(prefix="/elf-assistant", tags=["Elf Assistant"])


# ----------------------------------------------------------------------------------------------------------------------
#  🧭 API: 与 Elf Assistant 的对话接口
# ----------------------------------------------------------------------------------------------------------------------
# 用户通过该接口与 elf assistant 进行对话，返回对话结果
# ----------------------------------------------------------------------------------------------------------------------
class _ChatWithElfAssistantReqBody(BaseModel):
    article_id: int
    history: ChatHistory


def chat_with_elf_assistant(
    body: _ChatWithElfAssistantReqBody = Body(),
    openai_client: AsyncOpenAI = Depends(get_elf_openai_client),
) -> R[str]:
    pass
