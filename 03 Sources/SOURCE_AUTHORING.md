---
tags:
  - f1/source
  - workflow
status: verified
---

# 来源编写（Source Authoring）

这是新增或修改新闻来源的唯一操作入口。新闻来源不是“填一条 URL”就完成：必须先确认身份、Feed、内容边界和失败行为，再进入代码注册表。

## 入口关系

- 规则与验证门槛：[[SOURCE_STRATEGY]]
- 当前来源清单与失败候选：[[SOURCE_REGISTRY]]
- 抓取和去重流程：[[INGESTION]]
- 数据库来源字段：[[DATA_MODEL]]
- 代码路径：[[CODE_MAP]]

## V1 的最小路径

V1 只为普通 RSS/Atom 来源添加一条 `SourceConfig`，不为每个网站创建一个新类。

1. 在来源官网确认名称、主页、内容主题和原始发布者。
2. 找到站点公开的 RSS/Atom Feed；禁止凭 URL 猜测。
3. 手工请求 Feed，确认能解析出至少一条带标题和链接的 entry。
4. 按 [[SOURCE_STRATEGY]] 记录语言、国家、tier、抓取间隔和版权边界。
5. 在 [`backend/sources/registry.py`](../backend/sources/registry.py) 的 `SOURCES` 中加入配置。
6. 更新 [`03 Sources/SOURCE_REGISTRY.md`](SOURCE_REGISTRY.md)，保留验证日期、响应状态和失败候选。
7. 运行测试和一次本地 ingest；确认 `/api/sources` 有来源、`health` 会更新、重复 ingest 不重复写 Content。

## `SourceConfig` 模板

字段必须与 [`backend/sources/base.py`](../backend/sources/base.py) 的 dataclass 一致：

```python
SourceConfig(
    id="example-f1",
    name="Example F1",
    type="rss",
    homepage="https://example.com/f1/",
    feed_url="https://example.com/f1/feed/",
    language="en",
    country="GB",
    tier="SPECIALIST_MEDIA",
    fetch_interval_seconds=900,
    requires_auth=False,
),
```

`id` 一旦进入数据，应保持稳定；改 ID 会让系统把同一来源当成新的证据来源。`tier` 是来源类型，不是虚构的可信度百分比。`fetch_interval_seconds` 只表达默认节奏，仍受 Feed 行为、限流和失败重试约束。

## 可复用验证命令

把 `FEED_URL` 替换成待验证地址：

```bash
python3 -c 'import feedparser; u="FEED_URL"; f=feedparser.parse(u); print("entries=", len(f.entries), "bozo=", f.bozo); assert f.entries'
python3 -m pytest -q tests/test_core.py tests/test_fixture.py
python3 -m compileall backend
python3 -m uvicorn backend.main:app --reload --port 8765
curl -X POST http://127.0.0.1:8765/api/ingest
curl http://127.0.0.1:8765/api/sources
```

## 何时需要写适配器

只有来源没有可用 RSS/官方 Feed，且产品确实需要它时，才在 [`backend/sources/`](../backend/sources/) 增加适配器。适配器必须输出内部 [`RawContent`](../backend/sources/base.py)；不要让业务代码直接依赖 Agent-Reach、网页结构或第三方返回值。先读 [[AGENT_REACH]] 和 [[DECISIONS]]，不要为了一个候选来源预装浏览器、Cookie 或新基础设施。

## 证据状态

- `candidate`：发现了来源，但尚未完成验证。
- `verified`：主页、Feed、解析字段和失败行为已观察到。
- `enabled`：已写入注册表并参与 ingest。
- `degraded`：最近抓取失败，但保留历史证据。
- `disabled`：明确停止抓取。

Feed 可达不等于编辑质量、转载许可或长期稳定性已确认；这些结论必须分开记录。

## 相关文档

[[PROJECT]] · [[SOURCE_STRATEGY]] · [[SOURCE_REGISTRY]] · [[INGESTION]] · [[ARCHITECTURE]] · [[DATA_MODEL]] · [[OPERATIONS]] · [[TESTING]] · [[CODE_MAP]]
