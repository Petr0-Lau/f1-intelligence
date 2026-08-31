---
tags:
  - engineering
  - code-map
status: verified
---

# 代码地图（Code Map）

按一次新闻从来源进入 App 的真实路径查代码，避免只改表面症状。

## 主链路

```text
registry.py → rss.py → normalize.py → ingestion.py
    → article.py → ai/provider.py 或 ai/heuristic.py
    → stories/engine.py → editorial.py → ranking.py → api.py → mobile/App.tsx
```

| 责任 | 代码入口 | 相关文档 |
| --- | --- | --- |
| 来源配置 | [`backend/sources/registry.py`](../backend/sources/registry.py) | [[SOURCE_AUTHORING]] · [[SOURCE_REGISTRY]] |
| 输入契约 | [`backend/sources/base.py`](../backend/sources/base.py) | [[DATA_MODEL]] · [[INGESTION]] |
| RSS 抓取 | [`backend/sources/rss.py`](../backend/sources/rss.py) | [[SOURCE_STRATEGY]] · [[INGESTION]] |
| 原文提取与状态 | [`backend/sources/article.py`](../backend/sources/article.py) | [[INGESTION]] · [[DATA_MODEL]] |
| URL、文本、Hash | [`backend/sources/normalize.py`](../backend/sources/normalize.py) | [[INGESTION]] · [[TESTING]] |
| 重试、入库、编排 | [`backend/ingestion.py`](../backend/ingestion.py)、[`backend/scheduler.py`](../backend/scheduler.py) | [[ARCHITECTURE]] · [[OPERATIONS]] |
| 结构化输出 | [`backend/ai/schemas.py`](../backend/ai/schemas.py) | [[AI_PIPELINE]] |
| 本地规则回退 | [`backend/ai/heuristic.py`](../backend/ai/heuristic.py) | [[AI_PIPELINE]] · [[OPEN_ISSUES]] |
| 实时 Provider（Live Provider） | [`backend/ai/provider.py`](../backend/ai/provider.py) | [[AI_PIPELINE]] · [[DECISIONS]] |
| 模型能力比较（Model capability comparison） | [`backend/model_test.py`](../backend/model_test.py)、[`backend/model_test_ui.py`](../backend/model_test_ui.py) | [[API]] · [[AI_PIPELINE]] |
| Story 匹配与时间线 | [`backend/stories/engine.py`](../backend/stories/engine.py) | [[STORY_ENGINE]] · [[PRODUCT]] |
| Story 正文生成 | [`backend/editorial.py`](../backend/editorial.py) | [[AI_PIPELINE]] · [[DATA_MODEL]] |
| 排序 | [`backend/ranking.py`](../backend/ranking.py) | [[RANKING]] · [[USER_EXPERIENCE]] |
| API 读写入口 | [`backend/api.py`](../backend/api.py) | [[API]] · [[V1_ACCEPTANCE]] |
| SQLite 与迁移 | [`backend/db/core.py`](../backend/db/core.py)、[`backend/db/migrations/001_initial.sql`](../backend/db/migrations/001_initial.sql)、[`backend/db/migrations/003_story_body_and_fulltext.sql`](../backend/db/migrations/003_story_body_and_fulltext.sql)、[`backend/db/migrations/004_story_timeline_cleanup.sql`](../backend/db/migrations/004_story_timeline_cleanup.sql)、[`backend/db/migrations/005_story_relationship_cleanup.sql`](../backend/db/migrations/005_story_relationship_cleanup.sql) | [[DATA_MODEL]] · [[OPERATIONS]] |
| 移动端展示 | [`mobile/App.tsx`](../mobile/App.tsx) | [[USER_EXPERIENCE]] · [[API]] |
| 回归证据 | [`tests/test_core.py`](../tests/test_core.py)、[`tests/test_fixture.py`](../tests/test_fixture.py)、[`tests/test_provider.py`](../tests/test_provider.py) | [[TESTING]] · [[V1_ACCEPTANCE]] |

## 按任务找入口

- 新增 RSS 来源：先读 [[SOURCE_AUTHORING]]，通常只改 `registry.py` 和来源文档。
- 修复来源抓取：检查 `rss.py` → `normalize.py` → `ingestion.py`，不要在 API 层补丁。
- 修改自动抓取：检查 `scheduler.py` 的唤醒循环和 `ingestion.py` 的来源到期判断；SQLite 运行时只启用一个调度进程。
- 修复重复 Content：看 `canonicalize_url`、`content_hash` 和 `_content_id`，再看 `tests/test_core.py`。
- 修复错误 Story 合并：看 `classify` 的候选项、事件、标题和极性判断，再补一个最小 Fixture 或回归测试。
- 修改 AI 字段：先改 `ai/schemas.py`，同步 `provider.py`、回退实现、数据库写入和测试；不要解析模型自由文本。
- 比较模型能力：打开 `/model-test`；Provider key 只放服务端 `MODEL_TEST_PROVIDERS_JSON`，结果不入库、不接入发布链路。
- 修改客户端数据：先看 `api.py` 的 payload，再改 `mobile/App.tsx`；不要在客户端复制 Story 业务规则。
- 改数据库结构：新增数字迁移并同步 [[DATA_MODEL]]，不要用 `create_all()` 或手改本地 SQLite。

## 运行入口

- 快速检查：`python3 -m pytest -q`、`python3 -m compileall backend`
- 启动 API：`python3 -m uvicorn backend.main:app --reload --port 8765`
- 触发本地 ingest：`curl -X POST http://127.0.0.1:8765/api/ingest`
- 检查接口契约：[[API]]

## 相关文档

[[PROJECT]] · [[ARCHITECTURE]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[AI_PIPELINE]] · [[STORY_ENGINE]] · [[API]] · [[TESTING]] · [[OPERATIONS]] · [[V1_ACCEPTANCE]]
