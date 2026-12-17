import json
import os
from typing import Any

import redis.asyncio as redis

REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))


# 创建 Redis 的连接对象
redis_client = redis.Redis(
    host=REDIS_HOST,          # Redis 服务器的主机地址
    port=REDIS_PORT,          # Redis 端口
    db=REDIS_DB,              # Redis 数据库编号，0~15
    decode_responses=True     # 是否将字节数据解码为字符串
)


# 获取字符串缓存
async def get_cache(key: str):
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败:{e}")
        return None


# 获取 JSON 格式缓存：Redis 里存的是字符串，取出来要转回 dict/list
async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取json格式缓存失败:{e}")
        return None


# 设置缓存：dict/list 先转成 JSON 字符串再存，ex 过期秒数默认 360
async def set_cache(key: str, value: Any, expire: int = 360):
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.setex(key, expire, value)   # 顺序是 key, 秒数, 值
        return True
    except Exception as e:
        print(f"设置缓存失败:{e}")
        return None