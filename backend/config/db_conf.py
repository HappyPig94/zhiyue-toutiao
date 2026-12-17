"""
数据库配置：异步引擎 + 会话工厂 + 依赖项
账号密码从环境变量读取，不写死在代码里，避免泄露
"""
import os

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

# ============================================================
# 1. 连接串（数据库信息从环境变量拿，没配就用括号里的默认值）
# ============================================================
DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = os.getenv("MYSQL_DATABASE", "news_app")

ASYNC_DATABASE_URL = (
    f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)


# ============================================================
# 2. 异步引擎（全项目只建一个，别在函数里创建）
# ============================================================
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=False,          # 调试期可改 True 打印 SQL
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# ============================================================
# 3. 会话工厂
# ============================================================
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ============================================================
# 4. 依赖项（路由里用 Depends 调用它，自动开/关 session）
# ============================================================
async def get_database():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
