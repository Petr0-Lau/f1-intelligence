# V1 验收（V1 Acceptance）

## 状态

本地 V1 验收：2026-08-26 **PASSED，且证据边界已明确**。

| 要求 | 证据 | 结果 |
| --- | --- | --- |
| 多来源真实抓取 | 30 个实时 RSS 来源；最终运行抓取 941 条；30 条来源健康记录全部正常 | PASS |
| 标准化与去重 | 按来源隔离的规范 URL/内容 Hash；第二、第三轮均没有插入新 Content | PASS |
| 结构化增强/回退 | 通过校验的 Pydantic 增强、Claim、实体和中文字段；`provider_status=heuristic` | PASS |
| Story 与时间线行为 | 779 个 Story、60 个同 Story 关联、18 个新进展、797 个时间线事件 | PASS |
| Story 正文与类型行为 | 新 Story 默认是 Standalone；有意义的更新启用 Developing/时间线；正文和完整正文覆盖率已持久化 | 本地 PASS；实时文章覆盖率仍开放 |
| Fixture 评估 | 36 个案例/72 个实时 Feed 标题观察；可执行评估器在已审查标签内通过 36/36 | PASS |
| 移动端/API 流程 | Today、Latest、Developing、Search、Detail 和原始来源链接已在 390×844 浏览器尺寸下验证 | PASS |
| 人工检查 | 检查 20 个多来源 Story 的合并、术语、标题、时间线、归属和链接 | PASS |

以上不声称实时 AI 质量、iOS/Android 设备验证、生产基础设施、许可批准或产品市场匹配已经完成。最终真实样本没有标记为矛盾的配对；矛盾处理由聚焦的合成回归覆盖。

## 必须通过

- 从多个不同 F1 来源进行真实抓取。
- 具备规范 URL 和 Hash 去重的标准化 Content。
- 相关性、分类、实体、Claim 和中文摘要字段必须有经过校验的结构化输出，或有明确的回退状态。
- Story 创建、重复关联、新进展检测和时间线维护。
- 每个 Story 都有非空、受证据边界约束的中文正文；Standalone 详情没有空时间线；Developing 详情展示当前正文及带重要性的选择性时间线。
- Today/Latest/Developing 信息流、Story Detail 以及基础 Story/Driver/Team 搜索。
- 原始来源链接和归属。
- 重试、日志、迁移和错误处理。
- Obsidian 知识库与已实现行为一致。

## 最终测试

在真实数据上运行 `Fetch → Normalize → AI → Story Match → Rank → API → App`。人工检查至少 20 个 Story，覆盖重复 Story、错误合并、翻译、F1 术语、标题、时间线、来源归属和排序。

## 证据规则

本地测试和预览只证明本地行为。实时来源、Provider、设备、浏览器和生产环境结论必须分别提供实际观察证据。

## 相关文档

[[PROJECT]] · [[PRODUCT]] · [[V1_SCOPE]] · [[API]] · [[TESTING]] · [[OPERATIONS]] · [[DEVLOG]] · [[OPEN_ISSUES]]
