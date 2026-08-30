# F1 Intelligence Overnight Report

## Summary

- Iterations: 4
- Accepted: 4
- Rejected: 0
- Production incidents: no API outage observed; one local Web CORS failure was found and fixed (`unverified` over a longer window)

## Morning Brief

昨晚保留了 4 项可验证改进：Twikit 主读取恢复、Expo Web 本地端口兼容、已确认 Story 不再被后续转载降级、启发式全文不再重复段落。3 条历史确认不一致和 1,926 条重复正文已修复；服务器测试通过。仍需先用真实标注样本评估重复通用标题，不能直接提高合并阈值。

## System Health

- `verified` RSS snapshot: 27 of 29 sources healthy; one HTTP 403 and one timeout are under observation.
- `verified` Twikit primary累计观察到 117 条推文、10 条新增、无 Agent-Reach 回退；重启后计数已归零但健康状态正常。
- `verified` Database links: no duplicate Story-content links and no orphan Story/content links.
- `verified` 3 条“已确认 Claim / 未确认展示”不一致已降至 0，官方来源 Story 状态已恢复。
- `verified` 启发式 FULLTEXT 正文的 3,710 个完全重复段落已降至 0；同一真实 Story 的再生成从 2 段重复文本降至 1 段。
- `verified` 桌面与 390px Web 视图使用真实数据通过首屏和 Story 详情交互检查，未见控制台错误。
- `unverified` AI quality, model cost, full-list X freshness, and浏览器加载性能分布。

## Improvement kept

### Twikit private List compatibility

The legacy List-timeline API is unavailable upstream. The reader now uses authenticated List members and a rate-limit-safe rotating account timeline. Local and deployed tests passed, and the deployed primary path ingested a new tweet without fallback. Full-list freshness remains a monitored ceiling, not a completed claim.

### Expo Web local-origin compatibility

The client could reach the API tunnel but the browser blocked its non-8081 localhost origin. Loopback-only CORS now supports normal Expo Web ports while non-local origins still fail the regression check.

### Confirmed Story preservation

An official confirmation could be overwritten by a later unconfirmed update. The guard retains stronger confirmed/official evidence, keeps denials and contradictions visible, and corrected the 3 historical matches through a verified backup-backed migration.

### Heuristic full-text readability

The deterministic writer was re-stating the same fact in multiple outline sections. It now keeps facts in only their certainty-appropriate section, with an exact de-duplication guard at persistence. A verified backup-backed cleanup corrected 1,926 historical full-text bodies and removed 3,710 duplicate paragraphs.

## Rejected experiments

None.

## Needs user decision

None at this time.
