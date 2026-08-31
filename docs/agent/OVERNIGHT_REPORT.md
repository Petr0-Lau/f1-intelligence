# F1 Intelligence Overnight Report

## Summary

- Iterations: 11
- Accepted: 11
- Rejected: 0
- Production incidents: 1 short remote restart incident during deployment (path corrected, service recovered, no data loss observed)

## Morning Brief

昨晚保留了 11 项可验证改进：Twikit 主读取恢复、Expo Web 本地端口兼容、已确认 Story 不再被后续转载降级、启发式全文不再重复段落、纯非 F1 系列新闻不再进入后续摄取、泛化标题卡片不再重复空泛导语、未来同标题跨来源证据不再因缺少主题标签而被拆开，只读健康/去重探针、完整 List 轮转新鲜度监测、残留 Indy 历史卡片过滤，以及 Euro RX 历史卡片过滤。真实移动端首页的独立 Indy 卡片从 2 张降至 0 张，Euro RX 卡片从 1 张降至 0 张；历史证据未删除。部署过程中发生 1 次短暂重启事故，已恢复且未观察到数据丢失。完整 80 成员 List 轮转尚未完成，不能宣称实时覆盖；标题的中文生成质量仍需受预算约束的真实样本评估。

## System Health

- `verified` RSS snapshot: 27 of 29 sources healthy; ESPN remains an empty/WAF feed and F1 Analysis returned one HTTP 429. Both remain enabled pending repeated evidence and coverage comparison.
- `verified` Twikit primary累计观察到 117 条推文、10 条新增、无 Agent-Reach 回退；重启后计数已归零但健康状态正常。
- `verified` Database links: no duplicate Story-content links and no orphan Story/content links.
- `verified` 3 条“已确认 Claim / 未确认展示”不一致已降至 0，官方来源 Story 状态已恢复。
- `verified` 启发式 FULLTEXT 正文的 3,710 个完全重复段落已降至 0；同一真实 Story 的再生成从 2 段重复文本降至 1 段。
- `verified` 生产回放发现旧相关性规则会接受 29 条纯非 F1 系列内容；新规则在不误伤 Hadjar 跨系列 F1 报道的前提下拒绝它们。
- `verified` 桌面与 390px Web 视图使用真实数据通过首屏和 Story 详情交互检查，未见应用控制台错误；本地预览重启留下一个 Metro 断连告警。
- `verified` 最新 50 条卡片有 45 条使用泛化标题；这些卡片现展示已有的原始来源标题，而不是重复同一条中文模板导语。桌面和 390px Web 检查通过。
- `verified` 生产库发现 51 组完全相同的跨来源标题被历史拆分为不同 Story；新匹配器对其中满足保守护栏的未来证据会返回 `SAME_STORY`。历史库未改动。
- `verified` 重启前生产服务已暴露 List 轮转监测：快照为 80 个成员、3/80 已读、0 次完整轮转、未读成员最老等待 519 秒，主 Twikit 健康且无回退；52 条推文均为已知重复。
- `verified` 读路径保守过滤了历史纯 Indy/MotoGP/Euro RX Stories：本地和远端 today 前 30 条中三类均为 0；没有修改或删除数据库证据。
- `verified` 远端部署后 Twikit 主读恢复 healthy，最新快照为 80 个成员、0/80 已读、0 次完整轮转、未读成员最老等待 45 秒，计数因重启归零；无回退。
- `unverified` AI quality, model cost, full-list X freshness after a complete rotation, and浏览器加载性能分布。

## Improvement kept

### Twikit private List compatibility

The legacy List-timeline API is unavailable upstream. The reader now uses authenticated List members and a rate-limit-safe rotating account timeline. Local and deployed tests passed, and the deployed primary path ingested a new tweet without fallback. Full-list freshness remains a monitored ceiling, not a completed claim.

### Expo Web local-origin compatibility

The client could reach the API tunnel but the browser blocked its non-8081 localhost origin. Loopback-only CORS now supports normal Expo Web ports while non-local origins still fail the regression check.

### Confirmed Story preservation

An official confirmation could be overwritten by a later unconfirmed update. The guard retains stronger confirmed/official evidence, keeps denials and contradictions visible, and corrected the 3 historical matches through a verified backup-backed migration.

### Heuristic full-text readability

The deterministic writer was re-stating the same fact in multiple outline sections. It now keeps facts in only their certainty-appropriate section, with an exact de-duplication guard at persistence. A verified backup-backed cleanup corrected 1,926 historical full-text bodies and removed 3,710 duplicate paragraphs.

### F1-only intake boundary

Multi-series publishers were supplying pure MotoGP, IndyCar, NASCAR, Formula E, and ETRC coverage. The relevance boundary now rejects an explicit non-F1 series unless the title itself supplies F1 evidence or a recognized F1 entity. The deployment applies to future intake only; it preserves historical evidence for review.

### Generic-title card readability

AI rewriting is disabled, so deterministic templates collapse many multilingual titles into the same Chinese headline and then repeat it in the dek. The card now keeps that existing title but uses the already available source headline under `原始标题`. This makes cards distinguishable without asserting an unverified Chinese translation. It is a UI mitigation, not completion of headline generation quality.

### Exact-title cross-source attachment

The current matcher ignored a precise duplicate when it lacked a recognized topic. A real Liam Lawson report from two sources reproduced that failure. Exact, specific titles now attach only with a shared extracted entity; broad roundups remain non-mutating. The deployed classifier returns `SAME_STORY` for the actual pair. No historic Stories were merged.

### Full-List freshness observability

The member-rotation workaround had no evidence about slowest-member staleness. The reader now reports per-List progress and conservative unread-member age in `/api/health`, counting only successful reads. The first live snapshot is healthy but has completed 0 of 80 members; continued heartbeats must observe the existing 120-second cadence before making any scheduling change.

### Residual Indy visibility boundary

The real mobile feed exposed old pure Indy rows that had been accepted before the non-F1 boundary was added. The `Indy` marker and conservative read guard now remove only Stories whose entire linked evidence is explicitly non-F1; the same top-30 sample has 0 Indy/MotoGP cards after the change. Historic evidence remains intact.

### Euro RX visibility boundary

One pure Euro RX Story remained after the previous boundary. The three observed Euro RX spellings now use the same conservative guard; local and remote top-30 samples have 0 Euro RX cards after the change, while historic evidence remains intact.

## Rejected experiments

None.

## Needs user decision

Set a bounded daily AI budget, per-task token limit, and retry limit if live Chinese headline-quality experiments should proceed. Until then, no paid provider calls will be made.
