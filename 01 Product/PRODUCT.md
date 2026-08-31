# 产品定义

## 产品定位

F1 Intelligence 把嘈杂的 Formula 1 报道流整理成易读的中文 Story。Story 是由一条或多条来源报道组成、面向用户的新闻文章；只有明确持续演变的真实事件才会拥有时间线。

## 目标用户

核心假设：一名中文 F1 关注者会跟踪官方公告、英文专业媒体、记者和精选中文讨论，但无法高效地对齐重复或相互矛盾的报道。这是产品假设，不是已经通过外部研究验证的结论。

## 核心概念

- `Source Content`：来源内容，可以是 Article、RSS 条目、新闻稿、帖子或视频转录稿。
- `Claim`：从 Source Content 中提取的结构化陈述，同时保留确定性和确认状态。
- `Story`：面向用户的新闻文章，可以持续积累来源和 Claim。它默认是 `STANDALONE`，只有后续报道代表有意义的事件变化时，才会变为 `DEVELOPING`。

## 产品不变量

1. Story 是默认阅读对象；原始文章是支撑证据。
2. 保留不确定性。`may`、`reportedly` 和 `confirmed` 不能被压缩成同一个确定性等级。
3. 错误合并 Story 的危害大于出现重复 Story。
4. 每个摘要和正文段落都由与来源绑定的事实生成；时间线事件必须链接回有意义的来源变化。
5. 当中文文章属于转载或翻译时，优先使用英文原始来源。
6. 客户端展示原创 Story 正文和来源摘录/链接，不重新发布第三方文章全文。

## 核心流程

`Today → Story Card → Story Detail → summary / body / status / optional timeline / sources → original source`

## 成功信号

对于 V1 测试集，审查者可以检查至少 20 个生成的 Story，并且无需打开重复报道，就能识别事件、确认状态、来源多样性、时间线和原始链接。产品市场匹配、留存率和付费意愿仍未验证。

## 明确的非目标

评论、社区、私信、Fantasy、实时计时、Telemetry、AI 聊天、海报生成、社交网络、完整比赛中心、机器学习推荐、订阅、广告、付费墙、复杂 CMS、多编辑者管理后台和视频播放器系统。

## 相关文档

[[PROJECT]] · [[V1_SCOPE]] · [[USER_EXPERIENCE]] · [[STORY_ENGINE]] · [[SOURCE_STRATEGY]] · [[V1_ACCEPTANCE]]
