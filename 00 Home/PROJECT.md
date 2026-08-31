# F1 Intelligence

## 项目用途

面向中文 F1 用户的新闻情报聚合 App。产品核心不是展示更多 `Article`，而是把重复的来源内容组织成可以持续更新的 `Story`，让用户一次理解事件、确认状态、来源和后续变化。

## 当前状态

- 状态：Gate 0–5 已通过；已收集本地 V1 验收证据，但实时 Provider、设备和生产环境相关结论仍明确保持开放。
- 代码仓库：最初是空的 Git 仓库；此前没有产品代码或 Obsidian Vault。
- 知识库：本仓库根目录是唯一的 Obsidian Vault；`.obsidian/` 保存共享 Vault 设置，个人工作区状态被忽略。
- 当前运行时证据：可用 Python 3.9.6、FastAPI、Pydantic、feedparser、Uvicorn 和 pytest；可用 Node.js 24.16.0 与 npm 11.13.0；审计环境中没有 PostgreSQL、Redis、Docker 和 Agent-Reach CLI。
- Story 模型更新（2026-08-28）：Story 现在持久化 `title_zh`、`summary_zh`、`body_zh`、`story_type` 以及正文覆盖率/Provider 元数据；新 Story 默认为 `STANDALONE`，只有有意义的后续事件才会启用 `DEVELOPING` 时间线。新 Content 会尝试对关联页面做有界正文提取，并记录明确的完整正文状态。

## 最近的本地验收证据

- 最终三轮真实运行：30 个健康 RSS 来源、941 条 Content、779 个 Story、857 条 Claim 和 797 个时间线事件。
- 第一轮创建了 779 个 Story；第二、第三轮均没有创建新的 Content。
- 36 个案例、72 个标题的匹配 Fixture 在已审查的标签集合内通过 36/36。
- 人工检查了 20 个多来源 Story；原始链接和时间线均存在，检查样本中没有发现“宽泛汇总文章与窄主题 Story”错误混合。

## 导航

### 产品

[[PRODUCT]] · [[V1_SCOPE]] · [[USER_EXPERIENCE]]

### 架构与决策

[[ARCHITECTURE]] · [[DATA_MODEL]] · [[INGESTION]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[RANKING]] · [[DECISIONS]]

### 来源

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[AGENT_REACH]]

### 工程

[[TECH_STACK]] · [[CODE_MAP]] · [[API]] · [[OPERATIONS]] · [[TESTING]]

### 交付与证据

[[ROADMAP]] · [[V1_ACCEPTANCE]] · [[DEVLOG]] · [[OPEN_ISSUES]]

### 仓库规则

[[README]] · [[AGENTS]]

## Gate 台账

### Gate 0——仓库与运行环境：PASSED

证据：空 Git 仓库审计、运行时检查、包导入检查、发现阶段确认没有预先存在的 Vault，以及 Agent-Reach 未安装。当前项目 Vault 就是本仓库根目录。

### Gate 1——问题与证据：PASSED

用户明确提出的产品 Brief 已确认是本项目的问题和目标。外部用户需求、留存率和付费意愿尚未验证；V1 被视为面向个人/早期用户的产品，不代表产品市场匹配已经验证。

### Gate 2——PRD 与商业模型：PASSED

V1 范围、非目标和行为级验收记录在 [[V1_SCOPE]] 与 [[V1_ACCEPTANCE]] 中。本版本明确不做订阅和广告，因此商业化不适用于当前交付。

### Gate 3——架构与威胁模型：PASSED

见 [[ARCHITECTURE]] 与 [[DECISIONS]]。Agent-Reach 仍是可选能力适配层，不是业务依赖；本地优先基础设施是明确且可逆的选择。

### Gate 4——项目规则：PASSED

见仓库根目录的 `AGENTS.md`。

### Gate 5——任务拆分与发布计划：PASSED

见 [[ROADMAP]] 与 [[V1_ACCEPTANCE]]。用户的明确请求授权在这些边界内实现；生产部署和外部凭据变更仍是单独的审批点。

## 相关文档

[[README]] · [[AGENTS]] · [[PRODUCT]] · [[ARCHITECTURE]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]] · [[OPEN_ISSUES]]
