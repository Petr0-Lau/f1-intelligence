# API

## 读取接口

- `GET /api/health`：包含非敏感的 `ai_provider`、`ai_enabled`、`ai_model` 和 `x_reader` Provider 健康/计数状态。
- `GET /api/stories?section=today|latest|developing&limit=...`
- `GET /api/stories/{story_id}`
- `POST /api/stories/{story_id}/editorial-draft?supporting_limit=4`：运行事实包优先的编辑流水线并保存审阅草稿；响应不包含原始来源正文。
- `GET /api/stories/{story_id}/editorial-draft`：读取最近保存的草稿和最终审计结果。
- `GET /api/search?q=...`
- `GET /api/sources`
- `GET /api/model-test/config`：返回已配置的模型测试 Profile，不包含 API key。
- `POST /api/model-test/run`：抓取一条公开 RSS 条目及其完整文章，然后比较选定的服务端 Provider Profile；响应包含分析、纯译文、改写和耗时，但不包含原始文章正文或 key。

`GET /model-test` 提供本地专用的比较页面。模型测试（Model Test）路径与 Story 持久化和发布流水线隔离。

## 运维接口

- `POST /api/ingest?use_ai=false`：触发一次注册表抓取，不对每条内容调用 AI；之后可使用编辑草稿接口生成分阶段 MiniMax 草稿。`use_ai=true` 保留现有的 Story 增强兼容路径。

响应暴露 Story 字段、证据/来源链接、时间戳和状态，但不暴露 Provider key 或第三方文章全文。编辑草稿是审阅产物；只要归属、确定性或相似度/结构门禁任一失败，`ready_to_publish` 就为 false。

Story 列表响应包含 `story_type`、`timeline_enabled`、`title_zh`、`summary_zh`、`body_zh`、正文 Provider/覆盖率元数据、实体/来源数量和时间戳。详情响应包含当前 Story 正文和来源证据。只有 `timeline_enabled=true` 时才返回时间线数据；Standalone Story 不会获得占位时间线。来源记录只暴露有界摘录及完整正文状态，不暴露已存储的完整正文。

`POST /api/ingest` 会为每个新发现的 Content 尝试有界的关联页面提取。响应报告提取状态和受影响的 Story 正文刷新。普通 ingest 不会重复抓取已有 Content。

## 相关文档

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[USER_EXPERIENCE]] · [[OPERATIONS]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]]
