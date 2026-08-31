# 用户体验

## 导航

底部导航包含三个入口：`Today`（今日）、`Latest`（最新）和 `Search`（搜索）。从 Story Card 进入 Story Detail；Source Browser 是简单的来源列表/筛选界面。

## 今日（Today）

1. `Top Stories`：重要的当前 Story，而不只是最新条目。
2. `Developing`：近期来源增速较高或出现新进展的 Story。
3. `Latest`：面向希望查看完整信息流的用户，按最近更新展示。

## Story 卡片（Story Card）

展示标题、摘要/dek、状态、分类、实体标签、来源数量和更新时间。卡片不展示完整正文。状态文案用于解释不确定性，不展示虚假的精确评分。

## Story 详情（Story Detail）

### 独立 Story（Standalone Story）

展示标题、状态、摘要、正文、来源覆盖情况和来源列表。不渲染空的时间线区块。

### 发展中 Story（Developing Story）

展示标题、状态、摘要、正文、有意义的事件时间线和来源列表。正文是当前完整综合结果；时间线是历史变化记录。每个来源都打开其原始 URL。

## 状态

每个信息流都支持加载、空结果、错误和重试状态。应用绝不能用编造的新闻替代失败的实时请求。

## 视觉方向

采用紧凑但平静的体育媒体排版。速度感来自层级、时间戳和状态强调色，而不是 HUD、碳纤维纹理、霓虹、过度渐变、巨大 Logo 或玻璃拟态。

## 相关文档

[[PRODUCT]] · [[V1_SCOPE]] · [[RANKING]] · [[API]] · [`mobile/App.tsx`](../mobile/App.tsx) · [[V1_ACCEPTANCE]]
