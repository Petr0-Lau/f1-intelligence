# 架构（Architecture）

## 决策

采用模块化单体（Modular Monolith）：后端使用 FastAPI，第一版可运行的本地切片使用 SQLite，客户端使用 Expo/React Native，并保留可替换的来源与 AI 适配器。只有在有测量结果表明确有需要，或部署目标要求时，才引入 PostgreSQL/pgvector 和队列。

## 流程

```mermaid
flowchart TD
  Feed[官方/RSS/网页来源] --> Adapter[来源适配器]
  Adapter --> Raw[RawContent]
  Raw --> Normalize[标准化与去重]
  Normalize --> Article[新 URL 的 Article 提取]
  Article --> AI[事实提取与 Claim 分类]
  AI --> Match[保守的 Story 匹配器]
  Match --> Synthesis[Story 综合与可选时间线]
  Synthesis --> DB[(当前 SQLite / 后续 PostgreSQL)]
  DB --> Rank[可解释排序]
  Rank --> API[FastAPI]
  API --> App[Expo 移动客户端]
  AgentReach[Agent-Reach 可选能力层] -. 发现/读取回退 .-> Adapter
```

## 模块

- `backend/sources`：来源契约、注册表、RSS 适配器、有界 HTML 文章提取，以及封装在 `x_reader.py` 后的 Twikit → Agent-Reach X 回退路由。业务代码只依赖内部 `RawContent`，不直接依赖上游返回值。
- `backend/ingestion`：抓取、规范化、Hash、文章覆盖状态持久化和编排。
- `backend/ai`：结构化增强契约、OpenAI-compatible Provider 适配器和启发式回退。
- `backend/stories`：理解 Claim 的匹配、Standalone/Developing 分类、Story 创建/更新和有意义的时间线事件。
- `backend/ranking`：重要性、新鲜度、来源多样性和增速。
- `backend/api`：信息流、Story、搜索和来源接口。
- `backend/db`：SQLite 连接、迁移和 Repository。
- `mobile`：Expo 客户端；除了展示格式化之外，不重复实现业务规则。

## 信任边界

外部 Feed 和网页是不可信输入。系统使用大小/时间限制解析，先标准化并作为证据保存，绝不将其视为可执行内容。Provider key 只保留在服务端。客户端的来源链接仅用于外部导航。

## 失败模式

- 来源超时或 Feed 格式错误：记录失败，保留已有内容，并使用退避策略重试。
- 文章页不可用：保留 RSS 证据并标记 `RSS_ONLY`、`BLOCKED` 或 `FAILED`；绝不声称已经取得完整正文。
- 重复条目：按规范 URL/内容 Hash 空操作。
- AI 输出无效：拒绝结果，记录已脱敏的 schema 错误，并使用确定性回退。
- 匹配不确定：创建独立的 Story。
- 数据库迁移失败：停止启动，不隐式修改 schema。

## 威胁模型

资产包括 Provider key、本地数据库完整性、来源归属和用户信任。主要风险是通过任意来源 URL 发起 SSRF、恶意 Feed 内容、秘密泄露、Prompt Injection、过度收集文章文本以及错误合并 Story。缓解措施包括：生产环境只从注册表抓取、校验公开 HTTP URL、限制响应大小、不记录秘密、结构化校验、保留来源链接、使用保守阈值并保留证据元数据。残余风险是外部页面和来源可用性会随时间变化。

## 相关文档

[[PROJECT]] · [[PRODUCT]] · [[DATA_MODEL]] · [[INGESTION]] · [[AI_PIPELINE]] · [[STORY_ENGINE]] · [[RANKING]] · [[DECISIONS]] · [[CODE_MAP]]
