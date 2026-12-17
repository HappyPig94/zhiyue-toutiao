from typing import List

from pydantic import BaseModel, Field


# 一条聊天消息：谁说的（role）、说了什么（content）
class ChatMessage(BaseModel):
    role: str
    content: str


# AI 聊天接口的请求体：一串消息
class AIChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., min_length=1)