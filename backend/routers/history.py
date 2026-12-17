from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from models.users import User
from schemas.history import HistoryAddRequest, HistoryAddResponse, HistoryListResponse
from utils.auth import get_current_user
from utils.response import success_response
from crud import history

router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
    data: HistoryAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    record = await history.add_history(db, user.id, data.news_id)
    return success_response(message="添加成功", data=HistoryAddResponse.model_validate(record))


@router.delete("/delete/{news_id}")
async def remove_history(
    news_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    result = await history.remove_history(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="浏览记录不存在")
    return success_response(message="删除成功")


@router.get("/list")
async def get_history_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    rows, total = await history.get_history_list(db, user.id, page, page_size)
    history_list = [{
        **news.__dict__,
        "view_time": view_time
    } for news, view_time in rows]
    has_more = total > page * page_size

    data = HistoryListResponse(list=history_list, total=total, hasMore=has_more)
    return success_response(message="获取浏览历史成功", data=data)


@router.delete("/clear")
async def clear_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    count = await history.remove_all_history(db, user.id)
    return success_response(message=f"清空了{count}条记录")