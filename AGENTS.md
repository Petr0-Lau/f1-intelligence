# F1 Intelligence 仓库规则

## 权威来源

- 产品和验收要求：`01 Product/` 与 `06 Roadmap/`。
- 架构和数据契约：`02 Architecture/`。
- 来源和 Agent-Reach 发现结果：`03 Sources/`。
- 重要决策：`05 Decisions/DECISIONS.md`。
- 本仓库根目录是唯一的项目知识库文件夹；初始审计没有发现独立的 Obsidian Vault。

## 工作规则

- 保持 Story-first 模型：来源内容是证据；Story 是面向用户的对象。
- 将 Agent-Reach 隔离在 `backend/sources/` 后面；业务代码必须消费内部 `RawContent`，不能直接消费 Agent-Reach 输出。
- 优先使用 RSS 和官方 Feed，然后才考虑网页/浏览器提取。
- 不要把 secret 存入仓库。使用环境变量或本地忽略文件。
- Schema 变更必须增加带编号的 SQL migration，并同步更新 `02 Architecture/DATA_MODEL.md`。
- AI 输出必须结构化、经过校验、有版本记录，并在不含 secret 或第三方文章全文的前提下记录日志。
- 错误合并 Story 的代价高于重复 Story；不确定的匹配必须保持分开。
- 不要添加账号、支付、社交功能、实时计时、Telemetry 或 V1 非目标中列出的其他功能。

## 检查命令

```bash
python3 -m pytest -q
python3 -m compileall backend
```

在本地运行 API：

```bash
python3 -m uvicorn backend.main:app --reload
```

## 证据标签

在文档和交接记录中使用 `verified`、`inferred`、`unverified` 或 `not applicable`。本地 Fixture、构建、预览或静态检查不能证明实时 Provider、设备、浏览器或生产环境结论。

## 知识库

本仓库根目录是唯一的 Obsidian Vault。从 [[PROJECT]] 开始；修改来源时使用 [[SOURCE_AUTHORING]]，查找实现入口时使用 [[CODE_MAP]]。

## 相关文档

[[PROJECT]] · [[README]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]]
