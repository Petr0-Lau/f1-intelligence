# 摄取（Ingestion）

## 适配器顺序

`official API/feed → RSS/Atom → XReader (Twikit → Agent-Reach) → ordinary webpage → browser extraction`

RSS/Atom 使用 `feedparser`。可选的 X 来源使用 `backend/sources/x_reader.py`；Twikit 是主读取器，现有由 Agent-Reach 支持的 `twitter-cli` 路由作为回退。两者都返回同一个内部 `RawContent` 契约。

## 流程

1. FastAPI 启动时启动进程内 RSS 调度器。调度器每隔 `F1_RSS_SCHEDULER_POLL_SECONDS` 秒检查启用的来源，并仅在来源的 `fetch_interval_seconds` 到期时抓取。
2. 在有界超时和重试条件下，抓取 RSS/Atom 或配置的 X List/账号帖子。
3. 将标题、链接、内容、作者和发布时间解析为 `RawContent`。
4. 规范化跟踪参数，并统一空白字符/HTML。
5. 对标准化内容计算 Hash。X Content 先按 `tweet_id` 检查；其他来源继续使用规范 URL/Hash 规则。
6. 对 RSS URL 尝试有界 HTML 文章提取。X 帖子使用返回的帖子文本作为来源正文，不再把 `x.com` 重新抓作文章。
7. 记录 `content_fulltext_status`：`AVAILABLE`、`RSS_ONLY`、`BLOCKED` 或 `FAILED`。
8. 只增强新 Content，将其匹配到 Story，然后每个 ingest 批次只刷新一次受影响 Story 的正文。
9. 重试来源传输失败，并写入来源健康指标。

调度器默认使用 `F1_RSS_SCHEDULER_USE_AI=false`，因此 RSS 发现和证据收集不会被付费 AI 调用阻塞。只有在服务端使用单个受控 Worker 且确实需要额外延迟/成本时，才设为 `true`。基于 SQLite 的调度器应运行在一个后端进程中；任何额外 API 进程都应使用 `F1_RSS_SCHEDULER_ENABLED=false`。

设置 `F1_X_HANDLES` 以启用 X 账号来源，或只设置 `X_LIST_ID` 以启用一个精选 X List；同时设置时，handles 会作为该 List 的 Agent-Reach 回退。X session 值应放在仅服务端可读的环境变量或权限为 600 的 Cookie 文件中。`X_PROXY`/`TWITTER_PROXY` 让 X 请求通过已配置的代理；`X_POLL_INTERVAL_SECONDS` 控制调度器唤醒，`F1_X_FETCH_INTERVAL_SECONDS` 控制每个 X 来源，`F1_X_MAX_RESULTS` 限制每次读取数量。

## 版权边界

RSS 摘录仍是发现/证据字段。可用时，可以在本地存储清理后的来源正文用于事实提取，但不会把它作为全文返回给客户端，也不会复制进 `editorial_drafts`。客户端展示生成的 Story 文本、来源摘录和原始链接。许可状况和完整正文提取质量仍未验证。

## 相关文档

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[AGENT_REACH]] · [[ARCHITECTURE]] · [[DATA_MODEL]] · [[OPERATIONS]] · [[CODE_MAP]]
