# 技术栈（Tech Stack）

- 后端：兼容 Python 3.9 的 FastAPI、Uvicorn、Pydantic 2、feedparser，以及第一版可运行切片使用的 SQLite。
- 客户端：Expo/React Native/TypeScript，使用原生基础能力和尽量少的依赖。
- 生产数据库方向：只有部署和经过测量的检索量证明有必要时，才使用带 pgvector 的 PostgreSQL。
- 队列方向：先使用一个 Worker 进程；只有定时摄取需要持久化的分布式执行时，才引入 Redis 和队列。
- 测试：使用 pytest 做领域和 API 检查；使用 Fixture 数据集做 Story 匹配。

选择本地优先方案的原因记录在 [[DECISIONS]]：审计环境中没有 PostgreSQL、Redis、Docker 和 Agent-Reach。

## 相关文档

[[ARCHITECTURE]] · [[DECISIONS]] · [[OPERATIONS]] · [[TESTING]] · [[CODE_MAP]] · [[ROADMAP]]
