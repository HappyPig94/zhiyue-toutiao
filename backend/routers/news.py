from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from crud import news, news_cache
from cache.news_cache import update_cached_news_views


router = APIRouter(prefix="/api/news", tags=["news"])

# 接口实现流程
# 1. 模块化路由 -> API 接口规范文档
# 2. 定义模型类 -> 数据库表（数据库设计文档）
# 3. 在 crud 文件夹里创建文件，封装操作数据库的方法
# 4. 在路由处理函数里面调用 crud 封装好的方法，响应结果


@router.get("/categories")
async def get_categories(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_database)):
    # 先获取数据库里面新闻分类数据 -> 先定义模型类 -> 封装查询数据的方法
    categories = await news_cache.get_categories(db, skip, limit)
    return {
        "code": 200,
        "message": "获取新闻分类成功",
        "data": categories
    }


@router.get("/list")
async def get_news_list(
    category_id: int = Query(..., alias="categoryId"),
    page: int = 1,
    page_size: int = Query(10, alias="pageSize", le=100),
    db: AsyncSession = Depends(get_database),
):
    # 1. 处理分页规则：第几页、每页几条 -> 算出要跳过多少条
    offset = (page - 1) * page_size

    # 2. 查询这一页的新闻列表
    news_list = await news_cache.get_news_list(db, category_id, offset, page_size)

    # 3. 查询这个分类下的总条数
    total = await news.get_news_count(db, category_id)

    # 4. 判断后面还有没有更多（跳过数 + 本页条数 < 总数 就还有）
    has_more = (offset + len(news_list)) < total

    return {
        "code": 200,
        "message": "获取新闻列表成功",
        "data": {
            "list": news_list,
            "total": total,
            "hasMore": has_more
        }
    }


@router.get("/detail")
async def get_news_detail(
    news_id: Optional[int] = Query(default=None, alias="newsId"),
    id_: Optional[int] = Query(default=None, alias="id"),
    db: AsyncSession = Depends(get_database),
):
    # 教程约定参数叫 newsId，前端详情页传的是 ?id=xx，两个都接
    nid = news_id if news_id is not None else id_
    if nid is None:
        raise HTTPException(status_code=422, detail="缺少参数 newsId")

    # 1. 查详情（news_cache 里先翻缓存，没有才查数据库）
    detail = await news_cache.get_news_detail(db, nid)
    if not detail:
        raise HTTPException(status_code=404, detail="新闻不存在")

    # 2. 浏览量 +1（写数据库的操作不加缓存）
    await news.increase_news_views(db, nid)
    # 顺手把缓存里的 views 也 +1，不然缓存命中时看到的是旧浏览量
    await update_cached_news_views(nid)

    return {
        "code": 200,
        "message": "获取新闻详情成功",
        "data": detail
    }


@router.get("/recommend")
async def get_recommend_news(
    news_id: int = Query(..., alias="newsId"),
    limit: int = Query(default=5, ge=1, le=20),
    db: AsyncSession = Depends(get_database),
):
    recommend_list = await news_cache.get_recommend_news(db, news_id, limit)
    return {
        "code": 200,
        "message": "获取推荐新闻成功",
        "data": recommend_list
    }
