# 测试（Testing）

## 必需检查

- Python 编译/导入检查。
- API health，以及 Feed 的空结果/错误/重试行为。
- URL 规范化和内容 Hash 去重。
- 结构化输出校验和回退。
- 使用固定时间戳测试排序。
- 最终验收前，使用 50–100 条真实或获得许可的 F1 片段组成 Story 匹配数据集。
- 至少人工检查 20 个真实 Story，覆盖合并错误、翻译、术语、标题、时间线、来源归属和排序。
- Standalone/Developing Story 正文、完整正文状态、时间线重要性以及无空时间线行为。

## 数据集标签

`SAME_STORY`、`NEW_DEVELOPMENT`、`RELATED`、`CONTRADICTING`、`UNRELATED`，并包含翻译转载、过时更新、关键词相同但事件不同以及官方确认。

Fixture 不得包含秘密。优先使用公开来源 URL 和短证据摘录，而不是复制完整文章。

当前提交的 Fixture 是 `tests/fixtures/story_matching.json`，包含 36 个人工审查案例/72 个实时 Feed 标题观察。可执行评估器在已审查标签集合内通过 36/36；其中两组仅有标题的配对因为缺少发布时间顺序和 Claim 语境，明确允许 `RELATED_STORY`。存在聚焦的合成矛盾回归，但最终真实样本没有产生标记为矛盾的配对。这是本地 V1 证据，不代表生产准确率。

2026-08-26 的最终真实数据证据：30 个来源、941 条 Content、779 个 Story、857 个 Claim 和 797 个时间线事件；第二、第三轮 ingest 均没有插入新 Content，完成时 30 条来源健康记录全部正常。人工检查了 20 个多来源 Story。

当前正文流程测试覆盖 HTML 文章提取、RSS-only 回退标记、摄取持久化、无时间线的新 Story，以及将 Story 升级为 Developing 的有意义后续更新。迁移/回填检查还确认已有数据获得正文元数据，且旧正文不再为空。这些是本地 Fixture/数据库检查；关联页面的实时覆盖率和生成中文正文质量的人工审查仍未完成。

## 相关文档

[[V1_ACCEPTANCE]] · [[CODE_MAP]] · [[STORY_ENGINE]] · [[AI_PIPELINE]] · [[RANKING]] · [[OPERATIONS]] · [[ROADMAP]]
