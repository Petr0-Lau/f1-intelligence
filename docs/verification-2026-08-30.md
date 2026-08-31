# F1 Intelligence 运行核验与迭代记录

- 核验日期：2026-08-30（服务器日志为 UTC；服务器当前观测时间约为 2026-08-29 17:22 UTC）
- 服务器：`hermes-aliyun` / `47.116.60.76`
- 服务：`f1-intelligence.service`
- 证据标记：`verified` 为本次命令、接口或日志直接确认；`inferred` 为基于多次观测的判断；`unverified` 为当前没有真实 Provider 证据支持的结论。

## 结论

当前不能确认“所有新闻来源都可用且实时性都高”。实际情况是：RSS 大部分可读，但存在一个空 feed、一个超时源和多个技术上健康但内容陈旧的 feed；X 的 Twikit 主读可以恢复并成功读取，但 47 个账号批量轮询曾在连续 3 个请求后触发限流，Agent-Reach 回退也失败。

AI 改写链路的代码符合“先证据、后编辑、失败关闭”的规范；服务器当前没有配置 AI key，调度器也关闭了 AI，因此没有真实 Provider 改写质量可以验收。当前接口只生成 heuristic draft，发布闸门保持关闭。

## 1. 服务与部署状态

| 项目 | 结果 | 证据 |
|---|---|---|
| systemd 服务 | `active`、`enabled` | `verified`：远端 `systemctl --user is-active/is-enabled` |
| API 健康 | `status=ok` | `verified`：`GET /api/health` |
| 数据库迁移 | `006_x_tweet_identity.sql` | `verified`：`GET /api/health` |
| 启用来源 | 77 个：30 RSS + 47 X 账号 | `verified`：`GET /api/health`、`GET /api/sources` |
| 服务器代理 | 服务进程使用 `127.0.0.1:7890`，本地地址在 `NO_PROXY` | `verified`：服务进程环境与部署 unit |

## 2. RSS 来源可用性与实时性

### 可用性

在服务代理生效后，当前来源表观测到 30 个 RSS 中 28 个为 `healthy`，2 个异常：

- `espn-f1`：feed 可以响应，但解析结果没有 entries，不能作为可用 RSS 输入。
- `newsonf1`：本次调度观测为读取超时；之前曾成功，属于不稳定来源。

代理修复前直接访问还观测到 Autosport 405、BBC 连接重置、GPToday 网络不可达、RaceFans 403；同一批源通过服务器代理可以返回 XML 并解析。这个结果说明原问题部分来自服务器出网路径，而不是 RSS 解析器本身。`the-race` 在不同时间窗口可成功，不能按一次失败永久判定不可用。

ESPN 的官方 RSS 说明列出了 motorsports feed，但当前配置的 F1 feed 返回空内容；没有把未经验证的第三方转接源接入生产。[ESPN 官方 RSS 说明](https://www.espn.com/espn/news/story?page=rssinfo)

### 实时性

按服务器数据库中每个 RSS 来源的最新 `published_at` 观测：

- 17/30：最近 24 小时内；
- 5/30：最近 7 天内但超过 24 小时；
- 6/30：超过 7 天；另有 2 个没有可用 `published_at`。

技术上返回 200 或成功解析，不等于实时。以下来源已确认陈旧，不能作为实时新闻源：`the-f1-news`（2020）、`f1-stat-blog`（2022）、`the-checkered-flag-f1`（2024）、`motorsport-broadcasting`（2025）、`adam-cooper-f1`（2026-01-20）、`f1-analysis`（2026-07-28）。本轮没有擅自删除或禁用它们，以免把“可访问但不更新”伪装成“来源不存在”；应由来源治理决定保留、降级还是移除。

## 3. X / Twikit 主备读取

前序“接入 Twikit 主备 X 读取”进程已完成 Twikit 2.3.3 的当前 X Web bundle 兼容修复，并在服务器真实 session 上验证过 Twikit 返回 19 条 tweet。本轮继续用运行中的服务做了整批核验。

### 已确认

- Twikit 主读在连续失败达到阈值后会进入冷却，Agent-Reach 回退失败时不再对剩余账号重复等待完整超时。
- 冷却结束后，服务器日志和 `/api/health` 观测到 `active_provider=twikit`、`primary_health=healthy`；一次恢复窗口读取 330 条，全部为已有记录（`new_tweets=0`、`duplicate_tweets=330`），说明读取、标准化和跨账号 tweet 去重链路可工作。
- 47 个账号不是“每个都独立健康”。一次快照中有 15 个账号行健康、32 个账号行保留错误状态；状态会随着后续调度逐个更新。

### 真实限制

服务器日志明确记录：连续 3 个 Twikit 请求返回 `rate_limit`，随后切换 Agent-Reach；Agent-Reach 首次失败后，其余账号快速返回 `fallback_unavailable`。因此当前 120 秒账号轮询间隔不能证明 47 个账号的实时稳定性。更准确的判断是：主读可恢复，批量覆盖受 X 限流和回退可用性影响，实时性为 `inferred: 不稳定`。

## 4. AI 改写与发布规范

### 代码核验：`verified`

当前 Provider 流程包含事实提取、主张分类、研究补充、编辑角度、独立大纲、写作、归因、确定性、相似度和最终编辑审计。写作阶段接收结构化事实/角度/大纲，不直接把原始文章作为“翻译后改写”输入；段落要求携带 `fact_ids` 和 `source_ids`。

最终发布闸门要求：

- 研究阶段真实完成并满足多来源条件；
- 必要归因存在；
- 不确定性被保留；
- 无未支持主张；
- 词汇和结构相似度通过；
- 所有 AI 阶段都是真实 Provider 输出。

`publishArticle` 在闸门未通过时抛出 `PublishBlockedError`。当前 API 是 editorial draft 接口，不是绕过审计的自动发布接口。

### 服务器运行核验：`verified`

服务器实际配置为 `ai_enabled=false`，调度器 `F1_RSS_SCHEDULER_USE_AI=false`，AI key 为空。因此当前没有真实 OpenAI-compatible Provider 调用，也无法验证线上模型的事实质量、引用质量、成本或延迟。

真实请求 `POST /api/stories/story_0e46031ee235/editorial-draft?supporting_limit=4` 返回 200，但结果为 `provider_status=heuristic`，审计结果为：

- `ready_to_publish=false`；
- `all_ai_stages_live=false`；
- 多来源、归因、确定性和无未支持主张检查通过；
- 词汇相似度未通过；
- 阻断原因包含“存在非 live fallback”和“词汇重叠超过发布阈值”。

这说明系统当前是“能生成草稿，但不能把 heuristic 结果冒充成可发布 AI 成稿”，符合失败关闭要求。真实 Provider 质量仍为 `unverified`，需要以后在服务器配置合法 key 后单独进行模型测试；不应把模型测试结果直接发布。

## 5. 本轮迭代更新

### 已修改

1. `backend/ingestion.py`
   - 在全文抓取和 AI/启发式处理前提交新内容；全文写回后立即提交；每个 source 和 ingest source loop 结束时提交。
   - 修复了长时间网络或 Provider 调用持有 SQLite 写事务的问题。修复前真实 editorial-draft 请求曾返回 `database is locked`；修复后请求稳定返回 200。

2. `backend/sources/x_reader.py`
   - 为失败的 Agent-Reach 回退增加进程内冷却状态。
   - 回退第一次失败后，剩余账号快速返回 `fallback_unavailable`，避免 47 个账号逐个重复 30 秒级等待。
   - Twikit 恢复时清除回退冷却，允许重新使用主读。

3. `tests/test_x_reader.py`
   - 增加回退失败后冷却期间不重复调用回退 Provider 的回归测试。

4. `deploy/f1-intelligence.service` 与 `.env.example`
   - 增加 HTTP/HTTPS/NO_PROXY 配置入口；服务器 unit 已部署 `127.0.0.1:7890` 代理并重启验证。

### 没有擅自修改

- 没有为 ESPN 接入未经验证的第三方 feed。
- 没有自动删除陈旧 RSS 来源。
- 没有伪造或写入 AI key，也没有开启线上 AI 发布。
- 没有把 X 限流误报成“所有账号都已实时可用”。

## 6. 回归与交付证据

- 本地：`python3 -m pytest -q` → `34 passed`。
- 本地：`python3 -m compileall -q backend tests` → 通过。
- 远端：服务 `active`、`enabled`；手工 `POST /api/ingest?use_ai=false` → 200。
- 远端：修复后从 01:05 UTC 起的日志没有新的 `database is locked`；editorial-draft 连续请求均返回 200。

最终状态：RSS 具备大部分技术可用性，但不是全量实时；X Twikit 主读可用且可恢复，但 47 账号批量读取受限流影响；AI 规范的代码闸门已满足，线上真实 AI 改写尚未启用、尚未验收。
