# V1 范围

## 范围内

- 包含 `Top Stories`、`Developing` 和 `Latest` 的 Today 信息流。
- 按更新时间排序的 Latest 信息流。
- Story 详情：标题、摘要、可用的完整正文、状态、来源覆盖情况、可选时间线、实体和来源。
- 基础的 Story、车手、车队和实体搜索。
- 包含 20–40 个已验证 F1 来源的来源注册表，起步使用 RSS 和官方 Feed。
- 真实 RSS 抓取、URL/内容去重、标准化以及重试/日志记录。
- 结构化的相关性、分类、实体和 Claim 提取，带确定性回退与可选实时模型适配器。
- 保守的 Story 匹配：同一 Story、新进展、相关、相互矛盾或无关。
- 中文标题/摘要/正文字段，同时保留原始和标准化的英文数据。
- `STANDALONE` 与 `DEVELOPING` Story 类型；只有有意义的事件变化才启用时间线。
- 新 Content 的文章提取，带明确的 `AVAILABLE`、`RSS_ONLY`、`BLOCKED` 和 `FAILED` 覆盖状态。
- 无需登录的阅读体验。

## 范围外

包括 [[PRODUCT]] 中列出的全部非目标：账号、社交互动、商业化、实时计时、完整比赛中心和自动化的广泛网页抓取。

## 验收边界

只有端到端流程已经在真实 F1 来源上运行、客户端展示真实生成的 Story、原始链接可用，并且 20 个 Story 通过人工检查时，V1 才算可接受。单独的构建或本地 Fixture 不能作为充分证据。

## 相关文档

[[PROJECT]] · [[PRODUCT]] · [[USER_EXPERIENCE]] · [[ARCHITECTURE]] · [[SOURCE_REGISTRY]] · [[V1_ACCEPTANCE]] · [[ROADMAP]]
