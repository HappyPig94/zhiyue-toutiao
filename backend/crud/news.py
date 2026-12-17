from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category, News


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    # 按分类过滤 + 跳过 skip 条 + 只取 limit 条
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_news_count(db: AsyncSession, category_id: int):
    # 只数数量，不取数据 -> count() 比 len(全部查出来) 省内存
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_news_detail(db: AsyncSession, news_id: int):
    # 按主键查一条新闻，查不到返回 None
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def increase_news_views(db: AsyncSession, news_id: int):
    # 浏览量 +1：直接在数据库里 views = views + 1，不用先查再改
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def get_recommend_news(db: AsyncSession, news_id: int, limit: int = 5):
    # 先查出这条新闻属于哪个分类
    stmt = select(News.category_id).where(News.id == news_id)
    category_id = (await db.execute(stmt)).scalar_one_or_none()
    if category_id is None:
        return []
    # 同分类下、排除当前这条，按浏览量从高到低取 limit 条
    stmt = (
        select(News)
        .where(News.category_id == category_id, News.id != news_id)
        .order_by(News.views.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()