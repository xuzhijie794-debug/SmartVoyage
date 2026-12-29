# SmartVoyage · 智能旅行助手

> “2026 年 5 月 1 日从北京去成都，帮我查高铁二等座，再看看成都当天会不会下雨。”

SmartVoyage 把一次旅行咨询拆成多个任务。主助手识别出发地、目的地和日期，将车票与天气查询分别交给两个智能体，再把结果汇总到同一个对话窗口。用户可以继续追问“那飞机呢？”，也可以在页面里设置座席偏好。

这是一个面向本地单人使用的 Python 示例。票务、租车和保险使用示例数据，预订操作只返回模拟确认，不扣款、不出票。示例日期固定在 **2026 年 5 月 1 日** 附近，查询其他日期可能没有结果。

## 一次请求经过哪些服务

```mermaid
flowchart TD
    UI["浏览器 · 聊天与偏好"] --> API["FastAPI · 8080"]
    API --> C["ChatService · 意图识别与任务规划"]
    C <--> M["对话记忆 · MySQL"]
    C -->|A2A| W["天气助手 · 5005"]
    C -->|A2A| T["票务助手 · 5006"]
    C -->|A2A| P["行程助手 · 5007"]
    W --> WT["天气工具 · 8002"]
    T --> TT["票务工具 · 8001"]
    P --> PT["行程工具 · 8003"]
    WT --> DB[("MySQL")]
    WT --> Q["和风天气 · 可选"]
    TT --> DB
    PT --> DB
    PT --> V[("Milvus · 旅游团检索")]
```

| 模块 | 职责 | 代码入口 |
| --- | --- | --- |
| 对话入口 | 网页、普通回复、SSE 流式回复 | [api_server.py](api_server.py) · [static/index.html](static/index.html) |
| 主助手 | 识别意图、安排任务依赖、并行执行独立步骤 | [chat_service.py](chat_service.py) · [main_prompts.py](main_prompts.py) |
| 专项智能体 | 天气、火车票、航班、演出、租车、旅游团与保险 | [a2a_server](a2a_server/) |
| 工具服务 | 结构化查询、天气 API、向量检索和模拟预订 | [mcp_server](mcp_server/) |
| 记忆 | 管理短期对话、实体历史与偏好 | [memory.py](memory.py) |

主助手通过 A2A 分派任务，各专项智能体用 LangChain 选择工具。工具层使用 `python-a2a==0.5.4` 的 FastAPI 适配器，通过 `GET /tools` 和 `POST /tools/{tool_name}` 通信。接入标准 MCP Streamable HTTP 客户端时需要适配，直接填写 `/mcp` 无法连接。网页的 SSE 仅用于向浏览器推送回复。

## 本地运行

### 1. 准备 Python 环境

以下 PowerShell 命令在仓库根目录执行，使用 Python 3.12。先安装依赖，再从模板创建本机配置。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

用编辑器填写本地 `.env`。已有系统环境变量优先。所有可选项见 [.env.example](.env.example) 和 [config.py](config.py)。

| 配置 | 用途 |
| --- | --- |
| `DASHSCOPE_API_KEY`、`MODEL_NAME` | 对话与任务规划使用阿里云百炼，默认模型为 `qwen-plus`。旅游团检索还会调用 `text-embedding-v3` |
| `MYSQL_HOST`、`MYSQL_USER`、`MYSQL_PASSWORD`、`MYSQL_DATABASE` | 使用独立的本地 MySQL 测试实例，默认库名为 `travel_rag` |
| `WEATHER_SOURCE` | 默认 `db` 读取示例天气。改成 `api` 时填写 `QWEATHER_API_KEY` 和 `QWEATHER_API_HOST`，域名不带协议和路径 |
| `MILVUS_HOST`、`MILVUS_PORT`、`TOUR_GROUP_COLLECTION` | 仅旅游团语义检索需要运行 Milvus，默认连接本机 19530 端口 |

### 2. 导入演示数据

> [!WARNING]
> [建表脚本](sql/create_all_tables.sql) 会删除并重建 `travel_rag`。两个 SQL 文件使用固定库名，修改 `.env` 不会改变它们的操作目标。仅在确认没有同名业务数据的隔离测试实例中运行。

在仓库根目录打开 MySQL 命令行客户端，使用有建库权限的测试账号执行以下命令。运行服务时使用单独的应用账号，并授予它对演示库的读写权限。

```sql
SOURCE sql/create_all_tables.sql
SOURCE sql/insert_may01_data.sql
SELECT train_number, seat_type, price FROM travel_rag.train_tickets LIMIT 3;
```

**可选的旅游团检索**需要先启动 Milvus。[初始化脚本](sql/init_tour_group_rag.py) 会删除并重建配置中的同名集合，并调用外部向量模型，可能产生费用。确认使用专用测试集合后再执行。

```powershell
.\.venv\Scripts\python.exe -m sql.init_tour_group_rag
```

### 3. 启动服务

在仓库根目录分别打开终端，**每个命令占用一个终端**。先启动三项工具服务，再启动三个智能体，最后启动网页。等上一组服务监听端口后再继续。

```powershell
# 工具服务
.\.venv\Scripts\python.exe -m mcp_server.mcp_weather_server
.\.venv\Scripts\python.exe -m mcp_server.mcp_ticket_server
.\.venv\Scripts\python.exe -m mcp_server.mcp_trip_server

# A2A 智能体
.\.venv\Scripts\python.exe -m a2a_server.weather_server
.\.venv\Scripts\python.exe -m a2a_server.ticket_server
.\.venv\Scripts\python.exe -m a2a_server.trip_server

# 网页与 API
.\.venv\Scripts\python.exe -m api_server
```

打开 [旅行助手](http://127.0.0.1:8080/) 或 [交互式 API 文档](http://127.0.0.1:8080/docs)。在各终端按 `Ctrl+C` 停止服务。

### 4. 验证一次查询

先检查票务工具列表，再向主助手发送问题。第一条命令不调用模型，第二条会调用模型。

```powershell
Invoke-RestMethod http://127.0.0.1:8001/tools
$body = @{ message = "查一下2026年5月1日从北京到成都的高铁二等座" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8080/api/chat -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($body))
```

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| POST | `/api/chat` | 返回完整回复 |
| POST | `/api/chat/stream` | 逐段返回 SSE 消息，最后发送 `[DONE]` |
| GET | `/api/agents` | 查看智能体信息 |
| GET | `/api/memory` | 查看最近消息、偏好与任务上下文 |
| POST | `/api/memory/profile` | 通过 `{"profile":{"座席":"二等座"}}` 更新偏好 |
| POST | `/api/memory/clear` | 清理对话记忆，涉及持久化数据 |

## 测试与排查

```powershell
# 本地格式编码测试，无需数据库或密钥
python -m unittest tests.test_mcp_servers.TestFormatEncoder -v
```

- **工具连接失败**时，按架构图检查对应工具端口和智能体端口。工具层可直接访问 `/tools`。
- **有回复但查不到票**时，先核对 [示例数据](sql/insert_may01_data.sql) 中的日期、城市和座席，再检查应用账号的查询权限。
- **旅游团检索失败**时，核对 Milvus 集合名称、向量维度和模型访问权限。其他集成测试会连接本地服务或数据库，部分测试会调用付费模型。

## 隐私与使用边界

- 本项目使用全局对话实例，尚未实现登录或多用户数据隔离。请保持本机访问，不要直接暴露到公网。
- 模型服务会收到问题及相关对话上下文。启用天气 API 时，城市信息会发送至和风天气。请使用虚构示例，避免输入证件、联系方式和真实行程等敏感数据。
- MySQL 和本地日志可能保留对话内容。清理应用记忆后仍需单独管理日志和备份。提交前检查暂存内容，密钥只放在本地 `.env` 或系统环境变量里。
