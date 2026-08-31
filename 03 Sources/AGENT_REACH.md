# Agent-Reach 能力层

## 当前研究快照

- 版本已从当前 `main` 分支的 `pyproject.toml` 核验为 `1.5.0`，核验日期为 2026-08-26。
- Python 要求为 `>=3.10`；本机当前提供 Python 3.9.6，因此未安装该 CLI。
- Agent-Reach 将自己定位为安装器、路由器和健康检查能力层。调用方直接使用上游工具；它不是数据库、队列、业务逻辑层或内容 SDK。
- 零配置候选能力包括：通过 Jina Reader 读取网页、通过 yt-dlp 读取 YouTube、通过 feedparser 读取 RSS，以及 GitHub、V2EX 和基础 Bilibili。网页搜索通过 mcporter 使用 Exa。Twitter/X 和 Reddit 需要明确的登录/Cookie 路径，V1 不默认启用。

## 相关实现事实

- RSS 通道检查 feedparser 是否可用，但不拥有我们的 Content 模型。
- Web 通道通过 Jina Reader 读取公开 URL，响应上限为 5 MiB，并检测反爬页面。
- Twitter 在 `twitter-cli`、OpenCLI 和旧版 bird 之间选择，凭据与父进程环境隔离。
- Reddit 没有零配置路径；它会检查 OpenCLI/rdt-cli 登录状态，但不会自动刷新浏览器 Cookie。
- YouTube 会在宣称完全就绪之前探测 yt-dlp 和 JavaScript 运行时。

## 项目集成

X 回退适配器现已在 `backend/sources/agent_reach.py` 实现，并由 `backend/sources/x_reader.py` 统一路由。它将已安装的 `twitter` CLI 路由作为有界子进程调用，校验其 JSON 包络，并返回内部 `RawContent` 契约。如果配置存在，它以只读方式读取 Agent-Reach 配置，并只将两个 X 凭据传给该子进程；核心摄取逻辑不会导入 Agent-Reach 内部实现，也不会把 `doctor` 输出解析成内容。除非配置了 `F1_X_HANDLES` 或 `X_LIST_ID`，否则 X 来源仍保持禁用。

当前适配器支持账号时间线（`twitter user-posts`），而不是不受限制的搜索。这是有意的：精选账号白名单对 F1 新闻更可预测，也更有利于控制限流。只有在出现可测量的需求并制定明确来源策略后，才添加搜索。

项目机器仍使用 Python 3.9.6，且没有安装 `agent-reach`/`twitter` 命令。Twikit 主读取器与服务端运行时应使用 Python 3.10+；Agent-Reach 仅作为已存在的回退路由，需要服务端提供上游 `twitter` 命令。

V1 优先使用 RSS/官方 Feed。没有明确来源需求和授权时，不要安装可选的 Cookie/浏览器通道。绝不要把 Cookie 或 Token 放进 Git 或测试 Fixture。

## 主要参考

- https://github.com/Panniantong/Agent-Reach
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/pyproject.toml
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/llms.txt
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/rss.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/web.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/twitter.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/reddit.py
- https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/agent_reach/channels/youtube.py

## 相关文档

[[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[DECISIONS]] · [[OPEN_ISSUES]] · [[CODE_MAP]]
