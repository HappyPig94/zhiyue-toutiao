# 智阅头条（ZhiYue Toutiao）

一个基于 **FastAPI + Vue3** 的新闻资讯全栈项目：支持用户注册登录、新闻分类 / 列表 / 详情 / 推荐、收藏、浏览历史、Redis 缓存，以及接入大模型的 **AI 问答**。

> 项目名「智阅」= AI + 阅读；前端包名 `zhiyue-toutiao`。

---

## 功能特性

| 模块 | 说明 |
| --- | --- |
| 用户 | 注册 / 登录 / 用户信息 / 修改资料 / 修改密码，Token 鉴权 |
| 新闻 | 分类、列表（分页）、详情（浏览量 +1）、同分类推荐 |
| 收藏 | 收藏 / 取消收藏 / 收藏列表 / 清空收藏 / 是否已收藏 |
| 浏览历史 | 添加（重复浏览刷新时间）/ 删除单条 / 历史列表 / 清空 |
| 缓存 | Redis 缓存分类、列表、详情、推荐，带 TTL 过期与浏览量同步 |
| AI 问答 | 后端 `/api/ai/chat` 调大模型（智谱 BigModel，OpenAI 兼容接口），前端不暴露 API Key |

## 技术栈

- **后端**：Python 3.10、FastAPI、SQLAlchemy 2.0（异步）、aiomysql、Pydantic v2、Redis（redis-py 异步）、httpx、passlib + bcrypt
- **前端**：Vue 3、Vite、Vant、Pinia、Vue Router、Axios、marked + DOMPurify
- **数据库 / 缓存**：MySQL 8.0、Redis 5+

## 目录结构

```
zhiyue-toutiao/
├── backend/                  # FastAPI 后端
│   ├── main.py               # 入口：注册路由、CORS、全局异常处理
│   ├── ai/llm.py             # 大模型调用封装
│   ├── cache/news_cache.py   # 缓存 key 设计与读写
│   ├── config/               # 数据库 / Redis / 大模型配置（从环境变量读）
│   ├── crud/                 # 数据库操作（含 news_cache.py 缓存版）
│   ├── models/               # SQLAlchemy 模型
│   ├── routers/              # 路由：news / users / favorite / history / ai
│   ├── schemas/              # Pydantic 请求 / 响应模型
│   └── utils/                # 鉴权、响应封装、异常处理
├── frontend/                 # Vue3 前端
│   └── src/
│       ├── config/api.js     # 后端地址（baseURL）
│       ├── views/            # 首页、分类、详情、收藏、历史、AI问答、登录注册…
│       ├── store/            # Pinia：user / news / favorite / history
│       └── router/           # 路由
└── .env.example              # 环境变量示例
```

## 快速开始

### 1. 准备环境变量

把 `.env.example` 里的值配置成环境变量（或填到你的本地配置文件里），**不要把真实值提交到仓库**：

| 变量 | 说明 |
| --- | --- |
| `AI_BASE_URL` | 大模型接口地址，默认 `https://open.bigmodel.cn/api/paas/v4` |
| `AI_API_KEY` | 大模型 API Key |
| `AI_MODEL` | 模型名，默认 `glm-5.3-flashx` |
| `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_HOST` / `MYSQL_PORT` / `MYSQL_DATABASE` | MySQL 连接信息（默认库 `news_app`） |
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_DB` | Redis 连接信息（默认 `127.0.0.1:6379`） |

PowerShell 示例：

```powershell
$env:AI_API_KEY      = "你的key"
$env:MYSQL_PASSWORD  = "你的数据库密码"
```

### 2. 启动后端

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install fastapi uvicorn[standard] sqlalchemy[asyncio] aiomysql pymysql passlib[bcrypt] bcrypt redis httpx pydantic
uvicorn main:app --host 127.0.0.1 --port 8000
```

接口文档：http://127.0.0.1:8000/docs

### 3. 启动前端

```powershell
cd frontend
npm install
npm run dev
```

访问 http://127.0.0.1:5173 （前端默认请求 `http://127.0.0.1:8000`，见 `src/config/api.js`）

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/user/register` `/api/user/login` | 注册 / 登录 |
| GET | `/api/user/info` | 获取当前用户信息（需 Token） |
| PUT | `/api/user/update` `/api/user/password` | 修改资料 / 密码 |
| GET | `/api/news/categories` | 新闻分类（缓存） |
| GET | `/api/news/list` | 新闻列表，`categoryId` / `page` / `pageSize`（缓存） |
| GET | `/api/news/detail` | 新闻详情，`newsId` 或 `id`（缓存，浏览量 +1） |
| GET | `/api/news/recommend` | 同分类推荐，`newsId` / `limit`（缓存） |
| GET/POST/DELETE | `/api/favorite/...` | 收藏：check / add / remove / list / clear |
| POST/DELETE/GET | `/api/history/...` | 历史：add / delete/{news_id} / list / clear |
| POST | `/api/ai/chat` | AI 问答：`{"messages":[{"role":"user","content":"..."}]}` |

## 缓存设计

| Key 格式 | TTL | 内容 |
| --- | --- | --- |
| `news:categories` | 7200s | 新闻分类列表 |
| `news_list:{category_id}:{page}:{limit}` | 600s | 新闻列表 |
| `news_detail:{news_id}` | 1800s | 新闻详情 |
| `news_recommend:{news_id}:{limit}` | 600s | 推荐列表 |

读流程：先读 Redis → 命中直接返回 → 未命中查 MySQL → 转成可序列化结构 → 写回 Redis。

## 安全说明

- 仓库中**不包含任何 API Key、数据库密码**；`config/ai_conf.py`、`config/db_conf.py`、`config/cache_conf.py` 全部通过环境变量读取敏感配置。
- `.env` 已在 `.gitignore` 中忽略。