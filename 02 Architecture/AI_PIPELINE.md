# AI 流水线（AI Pipeline）

## 编辑边界

产品不实现 `source article → translation/paraphrase → publish`。
来源是证据，不是写作模板。编辑路径是：

`Source（来源） → Fact Extraction（事实提取） → Claim Classification（Claim 分类） → Multi-source Research（多来源研究） → Fact Pack（事实包） → Independent Angle（独立角度） → Independent Outline（独立提纲） → Original Composition（原创写作） → Attribution Check（归属检查） → Certainty Audit（确定性审计） → Similarity/Structure Audit（相似度/结构审计） → Publish Gate（发布门）`。

写作者只接收结构化事实、研究笔记、编辑角度和独立提纲，不接收原始来源正文。原始来源文本只允许出现在提取器和写作后的相似度审计中。

对于一篇 Story 文章，流水线会处理主要 Content 和有界数量的支撑 Content。结果是完整的中文 `title_zh`/`summary_zh`/`body_zh` 记录。`body_zh` 是 Story 的当前状态；Developing Story 的时间线仍是历史变化记录。Standalone Story 不会获得空的或编造的时间线。

## 分阶段 Provider 接口

`backend/ai/provider.py` 暴露 `NewsAIProvider`，包含以下阶段：

- `extractFacts`：创建与来源绑定的 `FactPack` 记录，包含已确认事实、报道 Claim、独家 Claim、引语、实体、日期、数字、不确定性和开放问题。
- `classifyClaims`：区分 `CONFIRMED_FACT`、`REPORTED_CLAIM`、`EXCLUSIVE_CLAIM`、`ANALYSIS` 和 `INFERENCE`。
- `enrichWithResearch`：合并独立提供的来源事实；不会假装一条 Feed 条目就是多来源研究。
- `createEditorialAngle` 和 `createIndependentOutline`：生成 `core_question`、读者价值、核心结论以及不依赖来源顺序的提纲。
- `writeArticle`：组合结构化的 `ArticleDraft`；每段都携带 `fact_ids`、`source_ids` 和确定性等级。
- `verifyAttribution`、`auditCertainty` 和 `auditSimilarity`：在发布前运行。如果最终审计未准备好，`publishArticle` 抛出 `PublishBlockedError`。

针对 Story 的编排还会记录关系和正文证据：提取状态为 `AVAILABLE`、`RSS_ONLY`、`BLOCKED` 或 `FAILED`；正文覆盖率为 `FULLTEXT`、`MIXED` 或 `RSS_ONLY`。没有可用完整正文时，系统保留明确受证据边界限制的正文，绝不把 RSS 摘录当成完整文章。

## 输出契约

每个 Job 都返回经过校验的 Pydantic 模型，包含 `schema_version`、`model`、`prompt_version`、`generated_at` 和类型化字段。无效 JSON 会被拒绝；不允许使用正则表达式解析自由文本。

精确的分阶段输出契约定义在 `backend/ai/schemas.py` 的 Pydantic 模型中。每个阶段产物都携带 `schema_version`、`model`、`prompt_version`、`generated_at` 和 `provider_status`。无效 JSON 或无效 Pydantic 输出绝不会成为实时产物。

## 现有 Story 增强

现有的 `enrich(raw, source_tier)` 函数仍作为 RSS 摄取和 Story 匹配的兼容路径。它生成当前数据库 schema 使用的较小 `Enrichment` 契约，不是文章写作路径。

因此，Story 路径是 `Content → Enrichment → 保守匹配 → 关系/类型决策 → 正文综合 → 可选时间线事件`。新 Story 是 `STANDALONE`；只有有意义的后续事件才会将其升级为 `DEVELOPING` 并启用时间线。

## 模型策略

规则和 Hash 先运行。本地启发式 Provider 是确定性的，在开发和离线运行时始终可用。`backend/ai/provider.py` 增加了仅服务端使用的 OpenAI-compatible Chat Completions 适配器。只有响应通过 JSON 和 Pydantic 校验后，才会写入 `provider_status=live`；`provider_status=heuristic` 表示没有配置 Provider，`provider_status=fallback` 表示已配置的 Provider 校验或传输失败。当前本地 Provider 配置为 MiniMax `MiniMax-M3`；由于当前使用的 MiniMax 契约没有记录该 OpenAI 参数，所以禁用 JSON mode，并启用 `reasoning_split`。

## 回退与重试

实时输出格式错误或不可用时，系统回退到确定性提取器，并记录 `provider_status=fallback`。请求带有有界的完成 Token 限制；只有临时传输错误、HTTP 429/5xx 才进行有界重试。日志记录 Provider/模型/状态元数据，绝不记录 API key、响应正文或第三方文章全文。正常摄取只增强新 Content；已有 Content 必须通过单独批准的重新处理操作。Provider 失败可以产生明确标记的回退产物，但回退状态绝不会对外展示为实时 AI。

## 术语

保留原始英文、规范化英文和中文输出。首批术语覆盖 undercut、overcut、dirty air、floor、front wing、porpoising、lift and coast、parc fermé、drivers、teams 和 circuits。

## 相关文档

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[STORY_ENGINE]] · [[PRODUCT]] · [[DECISIONS]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
