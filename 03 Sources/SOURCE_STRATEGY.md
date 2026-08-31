# 来源策略（Source Strategy）

## 来源层级（Tier）

`OFFICIAL`、`TIER_1_MEDIA`、`SPECIALIST_MEDIA`、`JOURNALIST`、`GENERAL_MEDIA`、`SOCIAL`、`COMMUNITY` 描述来源类型，不代表虚构的真实性百分比。

## V1 顺序

先使用 F1/FIA/车队官方 Feed 和成熟的英文 F1 媒体 RSS。只有确认身份、稳定 URL/Feed、更新行为、来源类型、版权边界和限流规则后，才加入来源。中文来源可以用于发现线索或补充本地语境；英文原文可用时，不要收集明显的转载内容。

## 频率

官方/突发：1–3 分钟；主流媒体：3–5 分钟；长尾来源：10–30 分钟，并根据 Feed 行为、robots、限流和成本调整。不要激进地请求页面。

## 验证清单

每一条注册表记录都要观察：真实主页、真实 Feed URL、手工 Feed 响应、标题/链接/发布时间字段、时区行为、重复行为、来源 Tier 和失败重试。禁止使用 AI 猜测 URL。

## 相关文档

[[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[AGENT_REACH]] · [[PRODUCT]] · [[DECISIONS]] · [[CODE_MAP]]
