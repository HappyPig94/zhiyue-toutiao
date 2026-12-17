from fastapi import APIRouter

from schemas.ai import AIChatRequest
from utils.response import success_response
from ai.llm import chat_with_llm

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/chat")
async def ai_chat(data: AIChatRequest):
    # 把前端传进来的一串消息转成字典列表，交给工具间的 chat_with_llm 去问大模型
    messages = [m.model_dump() for m in data.messages]
    content = await chat_with_llm(messages)
    return success_response(message="AI 回复成功", data={"content": content})