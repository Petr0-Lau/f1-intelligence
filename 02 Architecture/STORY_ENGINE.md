# Story 引擎（Story Engine）

## Story 语义

`Story` 是面向用户的新闻文章，不自动等同于持续发展的事件。每个新 Story 都以 `STANDALONE` 开始，`timeline_enabled=0`。只有当匹配器确认它属于同一个真实事件且发生了有意义的变化时，后续 Content 才能将它升级为 `DEVELOPING`。

## 匹配阶段

1. 拒绝 URL/内容完全重复的条目。
2. 提取 Claim 和规范化实体。
3. 从最近 14 天内最多检索 100 个候选项。
4. 计算仅基于标题的实体、标准化标题词、事件/主题标签以及不依赖时间的新鲜度重叠分数。
5. 应用保守分类：`SAME_STORY`、`NEW_DEVELOPMENT`、`RELATED_STORY`、`CONTRADICTING_CLAIM` 或 `UNRELATED`。
6. 将确认的事件关系映射为 `FIRST_REPORT`、`UPDATE`、`CONFIRMATION`、`DENIAL`、`CONTRADICTION` 或 `OFFICIAL_CONFIRMATION`；`BACKGROUND` 和 `COMMENTARY` 永远不会启用时间线。
7. 只有关系足够明确时才合并或更新；否则创建新的 Standalone Story。

## 规则

- 只有相同的车手/车队关键词并不足够。
- 确定性变化属于 Claim/时间线事件，不会自动触发 Story 合并。
- 后续官方确认会更新状态、标题、摘要、正文和时间线，但不会抹去早期报道。
- 矛盾会作为独立 Claim 和来源关系保留。
- 错误合并（False Merge）的代价高于重复 Story。
- 缺少事件标签不会阻止匹配；两个明确不同的事件标签会阻止匹配。
- 汇总、问答和直播博客标题属于 `RELATED_STORY`，绝不会改变窄主题 Story。
- 否定判断仅限于明确的 Claim 标记；例如 `didn't understand` 这类观点短语不当作矛盾。

## 时间线

只有观察到有意义的事件关系后才启用时间线。时间线描述事件变化，而不是文章发布数量：首发、更新、确认、否认、矛盾或官方确认。没有新事实的重复报道只作为来源附加，不新增事件。每个事件都有重要性和支撑 Content ID；只有 `NORMAL`、`MAJOR` 和 `DECISIVE` 事件会对外暴露。

## V1 上限

第一版实现使用有界候选扫描和 Token/实体重叠。`ponytail:` 上限：本地 Story 窗口内，每个新条目进行一次 O(n) 候选扫描；只有在 Fixture 或真实数据量证明它是瓶颈后，才迁移到 PostgreSQL 全文/向量检索。

## 相关文档

[[PRODUCT]] · [[ARCHITECTURE]] · [[DATA_MODEL]] · [[AI_PIPELINE]] · [[RANKING]] · [[TESTING]] · [[CODE_MAP]] · [[OPEN_ISSUES]]
