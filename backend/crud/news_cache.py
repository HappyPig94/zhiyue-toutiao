from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category, News
from schemas.base import NewsItemBase

from cache.news_cache import (
    get_cached_categories,
    set_cache_categories,
    get_cache_news_list,
    set_cache_news_list,
    get_cache_news_detail,
    set_cache_news_detail,
    get_cache_recommend_news,
    set_cache_recommend_news,
)
from crud import news as news_db


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    # 先尝试从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()  # ORM

    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    # 返回数据
    return categories


async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    # 先尝试从缓存获取新闻列表
    # 跳过的数量skip = (页码 - 1) * 每页数量 -> 页码 = 跳过的数量 // 每页数量 + 1
    page = skip // limit + 1
    cached_list = await get_cache_news_list(category_id, page, limit)  # 缓存数据 json
    if cached_list:
        # return cached_list  # 要的是 ORM
        return [News(**item) for item in cached_list]

    # 查询的是指定分类下的所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    # 写入缓存
    if news_list:
        # 先把 ORM 数据 转换 字典才能写入缓存
        # ORM 转成 Pydantic，再转为 字典
        # by_alias=False 不使用别名，保存 Python 风格，因为 Redis 数据是给后端用的
        news_data = [
            NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=False)
            for item in news_list
        ]
        await set_cache_news_list(category_id, page, limit, news_data)

    return news_list


async def get_news_count(db: AsyncSession, category_id: int):
    # 只数数量，不取数据 -> count() 比 len(全部查出来) 省内存
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_news_detail(db: AsyncSession, news_id: int):
    # 先尝试从缓存获取新闻详情
    cached_detail = await get_cache_news_detail(news_id)
    if cached_detail:
        return News(**cached_detail)

    # 缓存没有 -> 查数据库
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    news_detail = result.scalar_one_or_none()

    # 写入缓存：详情带正文 content，所以整条用 jsonable_encoder 转成字典
    if news_detail:
        news_data = jsonable_encoder(news_detail)
        await set_cache_news_detail(news_id, news_data)

    return news_detail


async def get_recommend_news(db: AsyncSession, news_id: int, limit: int = 5):
    # 先尝试从缓存获取推荐新闻
    cached_list = await get_cache_recommend_news(news_id, limit)
    if cached_list:
        return [News(**item) for item in cached_list]

    # 缓存没有 -> 查数据库（同分类、排除自己、浏览量高的优先）
    recommend_list = await news_db.get_recommend_news(db, news_id, limit)

    # 写入缓存
    if recommend_list:
        news_data = [
            NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=False)
            for item in recommend_list
        ]
        await set_cache_recommend_news(news_id, limit, news_data)

    return recommend_list