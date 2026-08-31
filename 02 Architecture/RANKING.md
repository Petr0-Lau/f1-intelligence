# 排序（Ranking）

V1 的排序可解释，并由配置驱动：

```text
score = importance × freshness × source_diversity × velocity × source_quality
```

V1 不使用机器学习推荐模型。`Top Stories` 使用 score，`Developing` 使用近期来源新增/Claim 变化，`Latest` 使用 `last_updated_at`。

排序函数是纯函数，并使用固定时间戳测试，因此可以在不执行数据库迁移的情况下调参。

## 相关文档

[[PRODUCT]] · [[USER_EXPERIENCE]] · [[STORY_ENGINE]] · [[API]] · [[TESTING]] · [[CODE_MAP]]
