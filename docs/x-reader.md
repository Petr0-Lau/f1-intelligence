# X 读取器（X Reader）

## 架构

`backend/sources/x_reader.py` 是摄取流程使用的唯一 X Provider 边界：

```text
X List 或 handles
       ↓
XReaderRouter
       ↓
TwikitXReader（主读取器）
       ↓ 有界重试和失败阈值触发后
AgentReachXReader → 已有 twitter CLI（回退）
       ↓
RawContent → tweet_id 去重 → 现有 Story/AI 流水线
```

`requirements.txt` 将 Twikit 固定为 `2.3.3`。它通过 Twikit 使用 X Web GraphQL，不需要 X Developer API key。项目不会调用 Twikit 的 `login`，只加载已有 session。

## 会话配置（Session configuration）

推荐配置 Twikit Cookie 文件：

```dotenv
X_COOKIES_PATH=/secure/path/x-cookies.json
```

文件可以是 Twikit JSON 对象，也可以是 Cookie-Editor JSON 列表。请保护它：

```bash
chmod 600 /secure/path/x-cookies.json
```

也可以在服务端受保护环境中设置 `X_AUTH_TOKEN` 和 `X_CT0`。如果这些值不存在，读取器还会复用已有的 Agent-Reach 凭据存储，但不会记录或复制这些值。不要把 Cookie 或 Token 放入 Git、README 文件、SQLite 或日志。

读取器从不自动执行用户名/密码登录。如果 session 过期，Twikit 会变为不健康，Router 使用 Agent-Reach，直到冷却期健康检查成功。

## List 与轮询

设置 `X_LIST_ID` 使用一个精选 List；它可以单独启用 Twikit List 读取。为空时，`F1_X_HANDLES` 启用已有的账号白名单。配置 List 后，`F1_X_HANDLES` 仍作为 Agent-Reach 的回退账号集合；如果 List 单独配置而没有 handles，Twikit 仍可用，但回退没有账号范围。

`X_POLL_INTERVAL_SECONDS` 控制调度器唤醒，默认 10 秒。`F1_X_FETCH_INTERVAL_SECONDS` 控制每个已配置 X 来源的间隔。保持账号轮询保守；每 10 秒读取一次 List，不等于每 10 秒轮询几十个账号。

`X_MAX_SOURCES_PER_BATCH` 限制一次摄取最多读取多少个账号，默认 2；其余账号保持待处理状态，等待后续调度周期。这个上限用于遵守 X 的请求限制，不是绕过限制的重试策略。

## Provider 切换

```dotenv
X_PRIMARY_FAILURE_THRESHOLD=3
X_PRIMARY_COOLDOWN_SECONDS=300
X_PRIMARY_RETRIES=1
X_RETRY_BASE_SECONDS=0.5
X_TIMEOUT_SECONDS=30
```

Twikit 默认接受一次有界重试，并加入指数延迟和抖动。连续失败达到配置阈值后，Router 切换到 Agent-Reach。冷却期结束后，Router 对 Twikit 做健康检查，只有读取成功才切回。一次临时失败不会永久禁用 Twikit。

使用下面的命令检查当前状态：

```bash
curl -fsS http://127.0.0.1:8765/api/health | python3 -m json.tool
journalctl --user -u f1-intelligence.service -n 100 --no-pager
```

关注日志中的 `[x-reader] provider=twikit status=ok`、`primary unhealthy, switching to agent-reach` 和 `twikit health restored, switching primary back`。

## 手工测试

在不进行付费 AI 增强的情况下运行一次摄取：

```bash
curl -fsS -X POST 'http://127.0.0.1:8765/api/ingest?use_ai=false'
```

直接测试 Provider 时，先检查 `/api/health` 中的 `x_reader`，再运行同一命令；响应会报告 `new_tweets` 和 `duplicate_tweets`。标准化记录包含 `tweet_id`、作者、文本、时间戳、URL、媒体和 Provider 元数据，而业务逻辑只消费 `RawContent`。

## 常见失败

- `session_missing`/`insecure_session`：配置有效的仅服务端 session，并设置 600 权限。
- `unauthorized`：X session 已过期或不被接受；手动刷新，必要时再重启。
- `rate_limit`：保持 List/账号间隔保守，并等待冷却。
- `graphql_error`/`parse_error`：Twikit 或 X Web GraphQL 已变化；固定经过测试的版本，并检查日志中已脱敏的 Provider 代码。
- `fallback_failed`：分别核验已有的 `twitter` 命令、Agent-Reach 配置、代理和凭据。
