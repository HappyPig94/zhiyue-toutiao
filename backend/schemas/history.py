from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from schemas.base import NewsItemBase


# 添加浏览记录 请求模型
class HistoryAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")


# 添加浏览记录 响应模型（一条浏览记录）
class HistoryAddResponse(BaseModel):
    id: int
    user_id: int = Field(alias="userId")
    news_id: int = Field(alias="newsId")
    view_time: datetime = Field(alias="viewTime")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


# 浏览历史列表里的一条：新闻 + 浏览时间
class HistoryNewsItemResponse(NewsItemBase):
    view_time: datetime = Field(alias="viewTime")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


# 浏览历史列表响应模型
class HistoryListResponse(BaseModel):
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )