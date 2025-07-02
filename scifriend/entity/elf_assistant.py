from typing import List, TypeAlias

from pydantic import BaseModel



class ChatMessage(BaseModel):
    """
    一条对话记录
    """
    role: str
    content: str


# 对话记录的 history
ChatHistory: TypeAlias = List[ChatMessage]
