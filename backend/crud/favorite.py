from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


# 检查收藏状态：当前用户 是否 收藏了这一条新闻
async def is_news_favorite(
    db: AsyncSession,
    user_id: int,
    news_id: int
):
    query = select(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(query)
    # 是否有收藏记录
    return result.scalar_one_or_none() is not None


# 添加收藏：给当前用户插入一条收藏记录
async def add_news_favorite(
    db: AsyncSession,
    user_id: int,
    news_id: int
):
    favorite = Favorite(user_id=user_id, news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite


# 取消收藏：按 用户 + 新闻 删除收藏记录，删到了返回 True，没删到返回 False
async def remove_news_favorite(
    db: AsyncSession,
    user_id: int,
    news_id: int
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


# 获取收藏列表：返回 (当前页的收藏记录, 收藏总数)
async def get_favorite_list(db: AsyncSession, user_id: int, page: int, page_size: int):
    # 先查这个用户一共收藏了多少条
    count_query = select(func.count(Favorite.id)).where(Favorite.user_id == user_id)
    total = (await db.execute(count_query)).scalar_one()

    # 再查当前页：新闻 + 收藏时间 + 收藏ID，按收藏时间倒序（最新收藏排前面）
    offset = (page - 1) * page_size
    query = (
        select(News, Favorite.created_at, Favorite.id)
        .join(Favorite, Favorite.news_id == News.id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await db.execute(query)
    rows = result.all()
    return rows, total


# 清空收藏列表：当前用户的收藏列表
async def remove_all_favorites(
    db: AsyncSession,
    user_id: int
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    # 返回一个删除的数量
    return result.rowcount or 0