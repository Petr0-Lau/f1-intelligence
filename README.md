# F1 Intelligence

F1 Intelligence 是一个以 Story 为核心的 F1 新闻情报 App：它收集经过验证的来源 Feed，标准化并去重 Content，以保守方式将报道归并为 Story，并提供移动端阅读界面。

## 运行后端

```bash
python3 -m pytest -q
python3 -m uvicorn backend.main:app --reload --port 8765
```

## 配置 AI Provider

后端支持 OpenAI-compatible Chat Completions 端点。将 `.env.example` 复制为 `.env`，填入 key 和端点，然后在启动 Uvicorn 前导出环境变量：

```bash
cp .env.example .env
# 编辑 .env：AI_PROVIDER_API_KEY、AI_PROVIDER_BASE_URL 和 AI_PROVIDER_MODEL
set -a; source .env; set +a
python3 -m uvicorn backend.main:app --reload --port 8765
```

`AI_PROVIDER_API_KEY` 仅供服务端使用，绝不发送到移动客户端或存入 SQLite。没有 key 时，应用使用确定性启发式实现；配置端点后，新 Content 使用实时 Provider；无效或不可用的 Provider 输出会经过校验，并明确回退。

当前本地配置使用 MiniMax `MiniMax-M3`：

```dotenv
AI_PROVIDER=openai_compatible
AI_PROVIDER_BASE_URL=https://api.minimaxi.com/v1
AI_PROVIDER_MODEL=MiniMax-M3
AI_PROVIDER_JSON_MODE=false
AI_PROVIDER_REASONING_SPLIT=true
AI_PROVIDER_MAX_COMPLETION_TOKENS=2048
```

API key 只放在被忽略的本地 `.env` 中；不要写入本 README、移动客户端或版本控制。

进行编辑草稿时，使用 `backend.ai.provider` 中的 `NewsAIProvider`。它的分阶段路径是事实提取、Claim 分类、指定来源研究、独立角度/提纲、结构化写作和失败关闭的归属/确定性/相似度审计。写作者接收结构化事实，而不是原始来源文章。现有的 `enrich()` 函数仍是 Story 摄取兼容路径。

后端启动时运行摄取调度器。它默认每 10 秒唤醒一次（取 `F1_RSS_SCHEDULER_POLL_SECONDS` 和 `X_POLL_INTERVAL_SECONDS` 中的较小值），并遵守每个来源配置的 `fetch_interval_seconds`。默认调度模式使用 `use_ai=false`，因此新的 RSS 证据不会卡在付费 AI 调用之后。需要时，在服务端环境中配置 `F1_RSS_SCHEDULER_ENABLED`、`F1_RSS_SCHEDULER_POLL_SECONDS`、`X_POLL_INTERVAL_SECONDS` 和 `F1_RSS_SCHEDULER_USE_AI`。

可选的 X 采集优先使用 `TwikitXReader`，并在失败时回退到现有 Agent-Reach 支持的 `twitter-cli` 路由。设置 `X_LIST_ID` 使用一个精选 List，或设置 `F1_X_HANDLES` 读取账号时间线。服务端必须提供 Python 3.10+、Twikit、已有的 `twitter` 命令和仅服务端的 X 凭据。适配器存储标准化的帖子元数据，按 `tweet_id` 去重，并把新帖子送入现有摄取/Story 流水线；它不会创建第二个 AI Agent。见 [`docs/x-reader.md`](docs/x-reader.md)。

如需在服务端关联 X，请导出 Cookie-Editor 的值，并在服务端 Shell 中运行 `agent-reach configure twitter-cookies --stdin`。适配器以只读方式读取该配置供 `twitter` 子进程使用；不会返回或记录凭据。请使用专门的 X 账号进行采集，因为基于 Cookie 的自动化可能触发平台限制。

需要时，手动触发一次真实的完整 RSS 摄取：

```bash
curl -X POST "http://127.0.0.1:8765/api/ingest?use_ai=false"
```

推荐批量刷新时使用 `use_ai=false`。它抓取新的 RSS 证据，尝试提取每个新发现关联页面的正文，创建/更新 Story，并持久化明确标记的正文。编辑草稿接口仍可用于带分阶段 AI 审计路径的审阅草稿。普通运行不会重新抓取已有 Content。

为某个 Story 生成仅供审阅的事实包优先草稿（加载 `.env` 后可能调用 MiniMax）：

```bash
curl -X POST "http://127.0.0.1:8765/api/stories/STORY_ID/editorial-draft?supporting_limit=4"
```

该接口保存结构化草稿和审计结果，从不保存原始文章全文。审计失败的结果仍可供审阅，但不能通过发布门。

## 模型测试实验室（Model Test Lab）

启动后端后打开 `http://127.0.0.1:8765/model-test`，比较多个 OpenAI-compatible Provider 对同一篇 RSS 文章的处理。实验室读取选定的 RSS 条目及其关联完整文章，将文章和可编辑的分析要求发送给每个选定 Profile，然后展示结构化分析、纯中文翻译、独立改写以及 RSS/正文/模型耗时。它只是评估界面，不写入 SQLite，也不发布。

在服务端使用一个被忽略的环境变量配置独立的 Provider key：

```dotenv
MODEL_TEST_PROVIDERS_JSON='[{"id":"openai","name":"OpenAI","provider":"openai-compatible","api_key":"$OPENAI_TEST_KEY","base_url":"https://api.openai.com/v1","model":"gpt-4o-mini"},{"id":"minimax","name":"MiniMax","provider":"minimax","api_key":"$MINIMAX_TEST_KEY","base_url":"https://api.minimaxi.com/v1","model":"MiniMax-M3","json_mode":false,"reasoning_split":true}]'
```

上面是 Shell 模板：导出前替换两个值；不要提交 key。浏览器不会收到 API key。RSS 和关联文章 URL 限制为公开 HTTP(S) 主机，以降低 SSRF 风险。Provider 错误会直接显示，不会被启发式回退替换。测试正文上限为 24,000 字符；更长的文章会在调用模型前停止，不产生误导性的部分翻译。

## 运行客户端

```bash
cd mobile
npm install
npm run web
```

客户端默认从 `http://127.0.0.1:8765/api` 访问后端。需要其他本地端点时，设置 `EXPO_PUBLIC_API_URL`。

## 项目知识库

本仓库根目录是项目唯一的 Obsidian Vault。在 Obsidian 中打开仓库文件夹，并从 [[PROJECT]] 开始。持久化的产品、架构、来源、决策和开发记录位于带编号的文件夹中。新增新闻来源的入口是 [[SOURCE_AUTHORING]]；[[CODE_MAP]] 将这些文档映射到实现代码。

## 证据边界

当前本地切片已针对 30 个实时 RSS Feed 和 941 条真实 Feed 条目运行。最终三轮运行创建了 779 个 Story；第二、第三轮没有插入新 Content。Story 正文/类型更新由本地 Fixture 测试和迁移/回填检查覆盖。MiniMax `MiniMax-M3` 已在本地配置，一次真实 Provider 调用和一次单条摄取已用 `provider_status=live` 验证。2026-08-30 已在服务器上验证 user-systemd 服务、数据库迁移和 X 回退摄取；Twikit 当前真实请求仍返回 `graphql_error`，因此不能声称主读取器已通过实时 X 质量验证。未声称完成 iOS/Android 设备验证、长期生产稳定性、实时 AI 编辑质量/成本、来源保留/许可和产品市场证据。

## 相关文档

[[PROJECT]] · [[V1_SCOPE]] · [[ARCHITECTURE]] · [[SOURCE_REGISTRY]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[OPERATIONS]]
