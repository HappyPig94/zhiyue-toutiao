# 新闻相关的缓存方法：新闻分类 / 新闻列表 / 新闻详情 / 新闻推荐的读取与写入
# key - value
from typing import List, Dict, Any

from config.cache_conf import get_json_cache, set_cache

CATEGORIES_KEY = "news:categories"


# 获取新闻分类缓存
async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)


# 写入新闻分类缓存：缓存的数据，过期时间
# 分类、配置 7200；列表：600；详情：1800；验证码：120  -- 数据越稳定，缓存越持久
async def set_cache_categories(data: List[Dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORIES_KEY, data, expire)


# ========= 新闻列表缓存 =========
# 分类 + 页码 + 每页数量 决定一个 key
# 例如 news_list:1:1:10 = 分类 1、第 1 页、每页 10 条
def get_news_list_key(category_id: int, page: int, limit: int) -> str:
    return f"news_list:{category_id}:{page}:{limit}"


# 获取新闻列表缓存
async def get_cache_news_list(category_id: int, page: int, limit: int):
    key = get_news_list_key(category_id, page, limit)
    return await get_json_cache(key)


# 写入新闻列表缓存：列表数据，过期时间默认 600 秒（10 分钟）
async def set_cache_news_list(
    category_id: int,
    page: int,
    limit: int,
    data: List[Dict[str, Any]],
    expire: int = 600
):
    key = get_news_list_key(category_id, page, limit)
    return await set_cache(key, data, expire)


# ========= 新闻详情缓存 =========
# 例如 news_detail:1 = 新闻 id 为 1 的详情
def get_news_detail_key(news_id: int) -> str:
    return f"news_detail:{news_id}"


# 获取新闻详情缓存
async def get_cache_news_detail(news_id: int):
    return await get_json_cache(get_news_detail_key(news_id))


# 写入新闻详情缓存：过期时间默认 1800 秒（30 分钟）
async def set_cache_news_detail(news_id: int, data: Dict[str, Any], expire: int = 1800):
    return await set_cache(get_news_detail_key(news_id), data, expire)


# 浏览量 +1 之后，把缓存里的 views 也同步 +1（详情还没被缓存就不用管）
async def update_cached_news_views(news_id: int):
    cached = await get_cache_news_detail(news_id)
    if cached:
        cached["views"] = cached.get("views", 0) + 1
        await set_cache_news_detail(news_id, cached)


# ========= 新闻推荐缓存 =========
# 例如 news_recommend:1:5 = 给新闻 1 推荐的 5 条
def get_recommend_key(news_id: int, limit: int) -> str:
    return f"news_recommend:{news_id}:{limit}"


# 获取新闻推荐缓存
async def get_cache_recommend_news(news_id: int, limit: int):
    return await get_json_cache(get_recommend_key(news_id, limit))


# 写入新闻推荐缓存：推荐列表变化快，过期时间默认 600 秒（10 分钟）
async def set_cache_recommend_news(
    news_id: int,
    limit: int,
    data: List[Dict[str, Any]],
    expire: int = 600
):
    return await set_cache(get_recommend_key(news_id, limit), data, expire)