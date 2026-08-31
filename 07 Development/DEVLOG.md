# 开发日志（Development Log）

## 2026-08-26——发现阶段与 Gate 0

- 阅读了引用附件中的完整 V1 目标 Brief。
- 确认仓库是没有产品文件或提交记录的空 Git 仓库。
- 确认 Python 3.9.6，以及 FastAPI/Pydantic/feedparser/Uvicorn/pytest 导入可用；Node.js 24.16.0 和 npm 11.13.0 可用。
- 确认没有安装 PostgreSQL、Redis、Docker 和 Agent-Reach CLI。
- 在 `/Users/petr0` 搜索 `.obsidian`；没有找到已有 Vault。本仓库根目录是唯一的项目知识库文件夹。
- 阅读 Agent-Reach 当前 `main` 元数据、安装指南、llms.txt 以及 RSS/Web/Twitter/Reddit/YouTube 相关通道实现。当前版本核验为 1.5.0；要求 Python >=3.10。

下一步：实现最小后端垂直切片，并在添加客户端代码前完成验证。

## 2026-08-26——初始来源探测

- 验证了六个可解析的 F1 RSS 来源：BBC Sport、RaceFans、F1i.com、The Race、Autosport 和 Motorsport.com。
- 拒绝被探测的 FIA Feed，因为没有返回条目；拒绝 PlanetF1 候选，因为返回 404。
- 这只是可达性/可解析性检查；来源质量和长期健康状态仍属于运维检查。

## 2026-08-26——后端与客户端垂直切片

- 增加了由迁移驱动的 SQLite schema、FastAPI 读取/摄取接口、RSS 适配器、规范 URL/内容 Hash 去重、结构化启发式增强、保守 Story 匹配和时间线事件。
- 真实 Smoke Run 从六个 Feed 抓取 232 条，创建 204 个 Story、11 个新进展和 8 个同 Story 关联；第二轮没有插入新 Content。
- 通过要求事件/标题语言重叠，而不是仅依赖相同车队/车手术语，修复了错误合并的根因；并增加回归覆盖。
- 增加了包含 Today、Latest、Search、Story Detail 和原始来源链接的 Expo/React Native 客户端。修复 CORS 并对齐 Expo 依赖后，390×844 浏览器 QA 通过。
- 已验证 `pytest`（5 个通过）、TypeScript、Expo export 和 `expo-doctor`（21/21）。实时 AI、设备构建和生产部署仍未验证。
- 增加了 36 个案例/72 个标题的审查 Fixture。第一版确定性基线通过精确标签 19/36；10 个 `UNRELATED` 案例均未发生变更，说明回退策略保守，但还不够准确，不能用于最终验收。
- 增加了有界的来源重试/日志，以及按来源隔离的 Content ID，使不同来源的联合发布 URL 仍作为独立证据保留。新一轮真实运行第一轮再次产生 232 条新条目，第二轮为零。

## 2026-08-26——最终本地 V1 证据与匹配器加固

- 将注册表扩展并实测到 30 个 RSS 来源。最终干净的三轮运行从 30 个健康来源抓取 941 条，创建 779 个 Story、857 个 Claim 和 797 个时间线事件；第二、第三轮均没有插入新 Content。
- 在共享边界处修复了三类已观察到的误报：仅使用标题的匹配特征，防止较长 RSS 摘录污染 Story 身份；明确不同的事件会阻止跨事件变更，而缺少事件标签仍可匹配；汇总/问答/直播博客候选不会变更既有 Story；`didn't understand` 不再被当作 Claim 否定；即使页脚提到 Formula 1，也会拒绝 FIA WRC 文章。
- 增加可执行的 36 案例/72 标题匹配评估器。全部 36 个案例都落在已审查标签内；有歧义的仅标题配对明确允许 `RELATED_STORY`。聚焦的矛盾回归通过，但最终实时样本没有矛盾配对。
- 从最终数据库中人工检查了 20 个多来源 Story。原始来源链接和时间线均存在；没有发现宽泛汇总到窄主题 Story 的混合。通用中文回退标题和保守拆分已记录为上限，不代表实时 AI 能力。

## 2026-08-26——AI Provider 适配器

- 通过 `AI_PROVIDER_API_KEY`、`AI_PROVIDER_BASE_URL`、`AI_PROVIDER_MODEL`、超时和有界重试设置，增加了仅服务端使用的 `openai_compatible` 配置。没有提交或暴露 key 给移动客户端。
- 增加 Chat Completions JSON mode、不可信来源 Prompt 边界、响应大小限制、传输/429/5xx 重试和 Pydantic 校验。有效结果标记为 `live`；没有配置时保持 `heuristic`；无效或不可用时明确标记为 `fallback`。
- 本地 HTTP Mock 契约测试验证了 Bearer 认证、模型/响应格式、结构化输出接收和无效输出回退。真实 Provider 调用等待下面的 MiniMax 配置。

## 2026-08-26——MiniMax 实时 Provider 验证

- 在服务端仅有的忽略文件 `.env` 中，通过 `https://api.minimaxi.com/v1` 配置 MiniMax `MiniMax-M3`；API key 没有提交、记录、存入 SQLite 或发送给移动客户端。
- 禁用 JSON mode 并启用 MiniMax reasoning split；增加有界的 `max_completion_tokens` 请求字段。
- 一次最小真实请求返回了结构化输出，`provider_status=live`，模型为 `MiniMax-M3`，并返回中文标题和通过校验的 Claim。
- 一次单条真实摄取探测在 SQLite 中持久化了 `provider_status=live` 和模型 `MiniMax-M3`。API health 返回 `ai_enabled=true` 和 `ai_model=MiniMax-M3`，没有暴露 key。
- 全量 30 来源实时增强、Provider 质量、成本、限流行为和生产部署仍未验证。

## 2026-08-27——事实包优先的编辑 Provider

- 增加了类型化的 `FactPack`、`ResearchedFactPack`、`EditorialAngle`、`IndependentOutline`、`ArticleDraft` 和编辑审计契约。
- 增加 `NewsAIProvider` 阶段：事实提取、Claim 分类、指定来源研究、独立角度/提纲、结构化写作、归属/确定性/相似度审计。
- 原始来源文本只传给提取阶段和写作后的本地相似度检查；写作 Prompt 只包含结构化事实和编辑规划数据。
- 在提取阶段增加来源绑定和段落级事实/来源引用，并加入 `publishArticle` 失败关闭行为。本地测试现在覆盖写作者边界、复制短语检测、不确定性/归属失败和最终门禁。
- 本地验证：`pytest` 通过 21 个，`compileall` 通过。未声称多阶段 MiniMax 实时文章质量。
- 增加失败关闭的数据迁移，确保此前保存的非实时结果不能继续保持可发布状态。

## 2026-08-28——隔离的模型测试实验室

- 增加本地专用的 `/model-test` 页面和 `/api/model-test/*` 接口，用于比较服务端配置的 OpenAI-compatible Provider，输入是一条 RSS 条目及其关联完整文章。
- 每个选定 Provider 接收同一篇文章和可编辑的分析要求；结果暴露结构化分析、纯中文翻译、独立改写以及 RSS/正文/模型/总耗时。
- Provider key 保存在 `MODEL_TEST_PROVIDERS_JSON`；页面只接收 Profile 元数据。该工具不写 SQLite，不进入 Story/编辑流水线，也不发布。
- 公开 HTTP(S) URL 校验降低 SSRF 风险。超过 24,000 字符的文章会在调用模型前停止，不返回误导性的部分翻译。当地测试 26 个通过；浏览器页面、失败状态和移动端宽度已验证。多 Provider 实时比较仍未验证。

## 2026-08-28——Story 正文与选择性时间线更新

- 增加有界的关联页面提取，并使用 `AVAILABLE`、`RSS_ONLY`、`BLOCKED` 和 `FAILED` 状态；完整正文不可用时，RSS 仍是发现/证据回退。
- 通过迁移 `003_story_body_and_fulltext.sql`、`004_story_timeline_cleanup.sql` 和 `005_story_relationship_cleanup.sql`，增加 Story 的 `story_type`、`timeline_enabled`、`body_zh`、正文版本/Provider/覆盖率元数据，以及事件重要性/标题/描述/支撑 Content 字段。
- 新 Story 没有时间线事件，默认为 Standalone。有意义的后续更新、确认、否认或矛盾会将 Story 升级为 Developing，并添加选择出的事件；普通评论/背景/转载只保留为来源证据。
- 摄取会刷新受影响 Story 的正文；Provider 或完整正文不可用时，本地路径明确受证据边界限制。移动端详情现在展示正文、覆盖率和条件性时间线。
- 增加文章提取、RSS-only 回退、Standalone 行为和后续更新的本地回归。实时完整正文覆盖率和实时生成正文的编辑质量仍未验证。

## 2026-08-29——按来源的 RSS 调度器

- 增加 FastAPI 生命周期任务，在短唤醒循环中检查启用来源，并遵守每个来源配置的抓取间隔。
- 自动发现默认使用启发式处理（`F1_RSS_SCHEDULER_USE_AI=false`），因此新的 RSS 证据不会被付费 AI 的延迟或配额阻塞。
- 增加进程内摄取锁和到期来源测试；SQLite 部署应只在一个后端进程中启用调度器。
- Agent-Reach 仍是本地未安装的可选来源适配器，不属于自动 RSS 路径。

## 2026-08-30——X Reader 生产服务器部署

- 增加 `TwikitXReader → AgentReachXReader` 路由，统一输出 `RawContent`，并按 `tweet_id` 在摄取边界去重。
- 服务器通过清华 PyPI 镜像安装 `twikit==2.3.3`；服务端复用已有的 Agent-Reach X 会话配置，不把 Cookie 或 token 写入仓库。
- `systemctl --user` 服务已启用并运行，迁移 `006_x_tweet_identity.sql` 已生效；远端测试通过 36 个，服务健康接口返回 `ok`。
- 真实服务器轮询中，Twikit 返回 `graphql_error`，路由器按阈值切到 Agent-Reach；一次实测收到 880 条 Tweet，其中 4 条新内容、876 条重复，Story 数增加 5。Twikit 主读取器的实时可用性仍待上游 Web GraphQL 变化后复测。

## 相关文档

[[PROJECT]] · [[ROADMAP]] · [[V1_ACCEPTANCE]] · [[SOURCE_REGISTRY]] · [[DECISIONS]] · [[OPEN_ISSUES]] · [[CODE_MAP]]
