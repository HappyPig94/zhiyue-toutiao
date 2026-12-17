import httpx
from fastapi import HTTPException

from config.ai_conf import AI_BASE_URL, AI_API_KEY, AI_MODEL


# 调用大模型（OpenAI 兼容的 /chat/completions 接口），返回回答的文字
async def chat_with_llm(messages: list) -> str:
    # 1. 没配 key 直接报错，别发请求
    if not AI_API_KEY:
        raise HTTPException(status_code=500, detail="AI 接口还没配置 API Key，请先在 config/ai_conf.py 里填上")

    # 2. 拼地址和请求头：key 放在 Authorization 里，只留在后端
    url = f"{AI_BASE_URL.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {AI_API_KEY}"}
    payload = {
        "model": AI_MODEL,
        "messages": messages,   # [{"role": "user", "content": "你好"}, ...]
        "stream": False,
    }

    # 3. 用 httpx 异步发请求（和 aiomysql 一样，等待时不卡住其他请求）
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"大模型接口请求失败：{e}")

    # 4. 大模型返回的不是 200，把它的错误信息带回来
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"大模型接口返回错误：{resp.text[:200]}")

    # 5. 从返回的 JSON 里取回答文字
    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        raise HTTPException(status_code=502, detail="大模型返回格式无法识别")