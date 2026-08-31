# 运维（Operations）

## 本地命令

```bash
python3 -m pytest -q
python3 -m uvicorn backend.main:app --reload
```

后端默认启动 RSS 调度器。它使用每个启用来源保存的间隔；调度器唤醒取 `F1_RSS_SCHEDULER_POLL_SECONDS` 与 `X_POLL_INTERVAL_SECONDS` 的较小值，默认 10 秒。当前注册表为更快的官方/主流媒体来源和更慢的长尾来源设置了不同节奏。

生产环境开关：

```dotenv
F1_RSS_SCHEDULER_ENABLED=true
F1_RSS_SCHEDULER_POLL_SECONDS=15
F1_RSS_SCHEDULER_USE_AI=false
F1_DB_PATH=/persistent/path/f1.db
X_POLL_INTERVAL_SECONDS=10
X_PRIMARY_FAILURE_THRESHOLD=3
X_PRIMARY_COOLDOWN_SECONDS=300
X_PRIMARY_RETRIES=1
X_TIMEOUT_SECONDS=30
X_COOKIES_PATH=/secure/path/x-cookies.json
X_LIST_ID=
F1_X_FETCH_INTERVAL_SECONDS=120
F1_X_MAX_RESULTS=20
```

使用 SQLite 时，保持一个启用调度器的后端进程。如果扩展 API Worker，只在一个进程中启用调度器，或将摄取移动到共享 Worker/队列。

## 运行信号

跟踪抓取次数、来源成功/失败、非 F1 数量、新建/已有 Story 数量、新进展、匹配失败、完整正文状态（`AVAILABLE`/`RSS_ONLY`/`BLOCKED`/`FAILED`）、正文覆盖率、AI 调用次数、启用实时 Provider 时的 Token/成本，以及 API 错误。

当前 `POST /api/ingest` 仍是显式的全量抓取触发器。启动调度器使用相同的摄取路径和按来源的到期检查，只对新插入的 Content 尝试关联页面提取。旧 Content 的重新处理有意保持独立。

X Provider 状态包含在 `GET /api/health` 的 `x_reader` 下。它报告当前 Provider、主/回退健康状态、最近轮询/成功时间、延迟、收到/新增/重复 Tweet 数量、失败次数和回退次数。Provider 与 Cookie 流程见 [`docs/x-reader.md`](../docs/x-reader.md)。

## 密钥与数据（Secrets and data）

Provider key 只放在服务端环境变量中。第一批来源不要求 Cookie。SQLite 数据保存在本地，并被 Git 忽略。在任何生产部署前才会加入备份与恢复；V1 开发阶段不声称已有生产部署。

完整正文仅在公开关联页面提取成功时清理并本地存储。当前服务器部署已创建一次数据库备份；长期保留、来源条款/许可和正式恢复策略尚未批准。这是运维/法律边界，不代表每个来源都允许本地存储。

## 相关文档

[[API]] · [[SOURCE_AUTHORING]] · [[SOURCE_REGISTRY]] · [[TECH_STACK]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
