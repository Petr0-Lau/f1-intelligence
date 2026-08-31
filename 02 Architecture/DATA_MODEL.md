# 数据模型（Data Model）

初始 schema 采用关系模型，并由迁移驱动。SQLite 是本地运行时；除生成式搜索索引之外，各表结构与 PostgreSQL 兼容。

## 实体

- `sources`：名称、类型、主页、Feed URL、语言、国家、tier、启用状态、抓取间隔、认证标记和健康检查时间。
- `contents`：来源、外部/规范 URL、外部 ID（X 使用 `tweet_id`）、标题、RSS 摘录、可选的清理后完整正文、完整正文状态、作者、语言、发布时间/抓取时间/发现时间以及内容 Hash。
- `stories`：双语标题/摘要/正文、`STANDALONE` 或 `DEVELOPING` 类型、时间线标记、状态、分类、重要性、首次/最后发现时间、来源数量、正文生成元数据和时间戳。
- `claims`：Content/Story 的 Claim 文本、主体/动作/事件、确定性、确认状态和结构化载荷。
- `entities`：规范化名称、类型和别名。
- `story_contents`：关联关系、主要来源/首发标记和时间戳。
- `story_events`：事件类型、重要性、标题/描述、发生时间/事件时间、支撑的 Content ID 和来源内容链接。
- `editorial_drafts`：与 Story 关联的结构化生成草稿和最终审计 JSON；原始来源正文不会复制到草稿记录。
- `content_entities`、`story_entities`：多对多实体关联。
- `race_weekends`：为未来的周末比赛中心预留的关联；V1 没有比赛中心 UI。

## 不变量

- 有值时，`contents.canonical_url` 必须唯一。
- 可用时，`contents.content_hash` 在每个来源内必须唯一。
- X 的 `tweet_id` 是跨 X 来源的摄取身份。历史上的跨来源重复会作为证据保留；新的 X Content 在 Story/AI 处理之前、摄取边界处被拒绝。
- API 绝不会将 `contents.fulltext` 作为不受限制的来源文章返回；`content_fulltext_status` 说明它是否可用。
- 一个 `story_contents` 对必须唯一。
- Story 来源数量由关联 Content 推导，而不是由用户输入。
- Claim 的确定性和确认状态分开存储。
- 每个 Story 都有非空的 `body_zh`；在本地回填运行前，旧数据标记为 `story_body.legacy.v0`/`RSS_ONLY`。
- `occurred_at` 仍是存储层的事件时间字段；API 暴露兼容别名 `event_time`。
- 删除来源不会静默删除其证据或 Story。

## 迁移策略

迁移位于 `backend/db/migrations/` 下，并按数字顺序运行。缺少迁移或迁移只完成一部分时，启动失败；不存在 `create_all()` 回退。

## 相关文档

[[ARCHITECTURE]] · [[INGESTION]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[API]] · [[DECISIONS]] · [[CODE_MAP]]
