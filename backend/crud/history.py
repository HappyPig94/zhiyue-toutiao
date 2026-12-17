from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


# 添加浏览记录：没有就新增；同一新闻再次浏览就刷新浏览时间
async def add_history(
    db: AsyncSession,
    user_id: int,
    news_id: int
):
    query = select(History).where(History.user_id == user_id, History.news_id == news_id)
    record = (await db.execute(query)).scalar_one_or_none()

    if record:
        # 以前浏览过：只把浏览时间更新成现在
        record.view_time = datetime.now()
        await db.commit()
        await db.refresh(record)
        return record

    # 没浏览过：插入新记录
    record = History(user_id=user_id, news_id=news_id)
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


# 删除单条浏览记录：按 用户 + 新闻 删除，删到了返回 True，没删到返回 False
async def remove_history(
    db: AsyncSession,
    user_id: int,
    news_id: int
):
    stmt = delete(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


# 获取浏览历史列表：返回 (当前页的记录, 总条数)
async def get_history_list(db: AsyncSession, user_id: int, page: int, page_size: int):
    # 先查这个用户一共浏览过多少条
    count_query = select(func.count(History.id)).where(History.user_id == user_id)
    total = (await db.execute(count_query)).scalar_one()

    # 再查当前页：新闻 + 浏览时间，按浏览时间倒序（最近浏览的在最前）
    offset = (page - 1) * page_size
    query = (
        select(News, History.view_time)
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset(offset)
        .limit(page_size)
    )
    rows = (await db.execute(query)).all()
    return rows, total


# 清空浏览历史：删除当前用户的全部浏览记录，返回删掉的数量
async def remove_all_history(
    db: AsyncSession,
    user_id: int
):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0