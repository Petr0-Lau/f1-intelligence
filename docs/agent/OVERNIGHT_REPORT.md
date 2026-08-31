# F1 Intelligence Overnight Report

## Summary

- Iterations: 36
- Accepted: 35
- Rejected: 2
- Production incidents: 4 short remote restart startup windows during deployment (service recovered, no data loss observed)

## Morning Brief

昨晚完成 36 轮观察/实验，保留 35 项、拒绝 2 项；第 36 轮针对固定 Today 100 中一条由 GPToday 与 RacingNews365 双来源提供的 Red Bull/Mekies/Verstappen Story 的泛化标题，加入精确标题护栏。固定回放的泛化标题由 59 降至 58，真实 API 卡片显示“梅基斯与维斯塔潘默契良好，红牛持续重建”；没有新增来源或模型调用。远端重启后 Twikit 恢复 healthy（92 条、0 新、0 fallback），完整 List 轮转尚未完成，不能宣称实时覆盖。

## Iteration 036 — Red Bull chemistry headline coverage

Problem: `verified` the real Today 100 contained a two-source `Red Bull has 'good chemistry' as Laurent Mekies and Max Verstappen continue rebuild` Story with available fulltext, but the card displayed `马克斯·维斯塔潘相关报道出现新进展`.

Hypothesis: `verified` an exact Red Bull + Laurent Mekies + Verstappen + good-chemistry predicate can expose the concrete relationship and team context without broad translation or historical mutation.

Change: `verified` added one deterministic branch and reused the existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.

Result: `verified` fixed replay generic display titles 59 → 58; Story `story_45009b062c2f` rendered `梅基斯与维斯塔潘默契良好，红牛持续重建`. Remote/local tests (71/87), compileall, mobile typecheck, API sampling, database integrity, and real Expo Web DOM smoke passed. Commit: `b59f9e2`.

Ceiling: `unverified` broader multilingual headline accuracy, live-provider quality, and complete List freshness; keep this exact predicate bounded until a labelled benchmark exists.

Final stopped-round recheck: `verified` service remained active/enabled and `/api/health` stayed `ok`; Twikit was healthy at 644 observed / 3 new / 641 duplicate tweets, seven direct 92-item reads, zero fallback, and `timeline_unverified` freshness. Enabled RSS health was 29/30 with ESPN as the sole empty-feed error. The rolling Today 100 still rendered the target concrete title (57 generic cards); database integrity remained clean at 0 duplicate links / 0 orphan Stories / 0 orphan links / 0 relevant-unlinked Content. Scheduler-window counts are observational, not a new benchmark.

Final handoff check after the documentation commit: `verified` service remained active/enabled and `/api/health` stayed `ok`; Twikit was healthy at 735 observed / 5 new / 730 duplicate tweets, eight direct reads with 91 latest items, zero fallback, and `timeline_unverified` freshness. Enabled RSS health remained 29/30 with ESPN as the sole empty-feed error; Today 100 remained at 57 generic cards and the target concrete title. Database integrity remained clean at 0 duplicate links / 0 orphan Stories / 0 orphan links / 0 relevant-unlinked Content. This is an observational handoff snapshot, not a new iteration.

## Iteration 035 — Italian Grand Prix schedule headline coverage

Problem: `verified` the real Today 100 snapshot contained a two-source `2026 F1 Italian Grand Prix - Monza Time Schedule` Story with available fulltext, but the card displayed `意大利大奖赛相关报道出现新进展`.

Hypothesis: `verified` a narrow 2026 Italian Grand Prix + Monza + schedule predicate can expose the concrete timetable without broad translation or historical mutation.

Change: `verified` added the deterministic branch and reused the existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.

Result: `verified` fixed replay generic display titles 59 → 58; the post-deploy rolling API sample rendered `2026年F1意大利大奖赛蒙扎赛程一览` and measured 57/100 generic titles after new data arrived. Remote/local tests (71/87), compileall, mobile typecheck, API sampling, database integrity, and real Expo Web DOM smoke passed. Commit: `982e248`.

Ceiling: `unverified` broader multilingual headline accuracy, live-provider quality, and complete List freshness; keep this exact predicate bounded until a labelled benchmark exists.

Final post-report recheck: `verified` service remained active/enabled and `/api/health` stayed `ok`; Twikit was healthy at 184 observed / 1 new / 183 duplicate tweets, zero fallback, two direct 92-item reads, and `timeline_unverified` freshness. Enabled RSS health was 29/30 with ESPN as the sole empty-feed error. Database counts were 3,609 Contents, 2,603 Stories, 2,692 Claims, 2,692 Story-content links, and 55 Story-event links; integrity stayed clean.

## Iteration 034 — Ralf Schumacher jet-ski accident headline coverage

Problem: `verified` the real Today 100 snapshot contained a BREAKING Story titled `F1 star Ralf Schumacher injured in jet ski accident after boat capsizes`, linked to two sources with one available fulltext row, but the card displayed `F1相关报道出现新进展`.

Hypothesis: `verified` a narrow Ralf Schumacher + jet-ski + accident/crash/capsize predicate can expose the concrete event without broad translation or historical mutation.

Change: `verified` added the deterministic branch and reused the existing read-time display gate. No source, schema, API, provider, budget, or stored-row change.

Result: `verified` fixed replay generic display titles 61 → 60; the post-deploy rolling API sample rendered `拉尔夫·舒马赫遭遇喷气式摩托艇事故` and measured 59/100 generic titles after new data arrived. Remote/local tests (71/87), compileall, mobile typecheck, API sampling, database integrity, and real Expo Web DOM smoke passed. Commit: `ae074f3`.

Ceiling: `unverified` broader multilingual headline accuracy, live-provider quality, and complete List freshness; keep this exact predicate bounded until a labelled benchmark exists.

Final post-report recheck: `verified` service remained active/enabled and `/api/health` stayed `ok`; Twikit was healthy at 367 observed / 2 new / 365 duplicate tweets, zero fallback, four direct reads with 93 items latest, and `timeline_unverified` freshness. Enabled RSS health was 29/30 with ESPN as the sole empty-feed error. Database counts were 3,603 Contents, 2,599 Stories, 2,687 Claims, 2,687 Story-content links, and 53 Story-event links; integrity stayed clean.

## System Health

- `verified` Iteration 033 final runtime: service active, `/api/health` status `ok`, 30 sources enabled, Twikit primary healthy with 93 observed tweets (0 new, 93 duplicates), zero fallback, and `timeline_unverified` freshness after one 93-item direct read.
- `verified` Final post-report recheck: Twikit remained healthy at 186 observed tweets (0 new, 186 duplicates) after two direct 93-item reads, zero fallback; 29/30 enabled RSS sources were healthy with ESPN as the sole empty-feed error.
- `verified` Iteration 033 database: 3,594 Contents, 2,593 Stories, 2,681 Claims, 2,681 Story-content links, 53 Story-event links; duplicate Story-content links and orphan Stories/links were 0/0/0.
- `verified` Final post-report database recheck: 3,597 Contents, 2,596 Stories, 2,684 Claims, 2,684 Story-content links, 53 Story-event links; duplicate Story-content links and orphan Stories/links remained 0/0/0.
- `verified` Iteration 033 API medians after deployment were 482.62/479.12/475.18 ms for Today/Latest/Developing (six sequential samples each); scheduler contention prevents attributing the small change to the title branch. Local/remote tests, compileall, mobile typecheck, and real Expo Web DOM smoke passed.
- `verified` Iteration 032 final runtime: service active, `/api/health` status `ok`, 30 sources enabled, and Twikit primary still active with no Agent-Reach fallback. The post-restart snapshot recorded one Twikit timeout (`primary_health=degraded`, `consecutive_failures=1`); full List freshness remains `timeline_unverified`.
- `verified` A later final source recheck found 13/30 enabled RSS sources healthy and 17 timeout/empty-feed errors; `backend.health_check --api` returned degraded. This live upstream/network snapshot was recorded without disabling sources or changing cadence.
- `verified` Iteration 032 database: 3,582 Contents, 2,581 Stories, 2,669 Claims, 2,669 Story-content links, 53 Story-event links; duplicate Story-content links and orphan Stories/links were 0/0/0.
- `verified` Iteration 032 API medians after deployment were 473.76/472.20/472.47 ms for Today/Latest/Developing (six sequential samples each); this scheduler-contended sample is not claimed as a code-level latency improvement. Local/remote tests, compileall, mobile typecheck, and real Expo Web DOM smoke passed.

### Pirelli/Alonso safety headline coverage

Problem: `verified` two identical cards in a fixed Today snapshot used `费尔南多·阿隆索相关报道出现新进展` despite a source headline naming an unusual failure and resumed safety talks.

Fix: `verified` added one deterministic Pirelli + Alonso + `safety talks` + `failure` branch and reused the existing read-time display gate. Historic Stories and source evidence were not rewritten.

Result: `verified` fixed-snapshot generic titles fell 64 → 62; both observed cards render `费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论`. No source, AI, schema, or API contract change was made. Commit: `64e26dd`.

### Audi momentum headline coverage

Problem: `verified` two GPToday/RacingNews365 cards shared the full Audi headline and available article evidence, but both displayed `奥迪相关报道出现新进展`.

Fix: `verified` added one exact `Audi issue dampener following bright F1 run` branch and reused the existing read-time display gate. Historic Stories and source evidence were not rewritten.

Result: `verified` fixed-snapshot generic titles fell 62 → 60; both cards render `奥迪连续四场得分后为近期F1势头降温`. No source, AI, schema, or API contract change was made. Commit: `d56b9c6`.

- `verified` RSS snapshot at 2026-08-31T02:02Z: 29 of 30 enabled sources healthy; ESPN remains an empty/WAF feed and is still enabled with a 3600-second interval. The earlier F1 Analysis 429 recovered; no new retry was logged after the restart during the observation window.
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
- `verified` 远端部署后 Twikit 主读恢复 healthy；此前快照为 80 个成员、0/80 已读、0 次完整轮转、未读成员最老等待 45 秒，计数因重启归零；无回退。
- `verified` 迭代 015 重启后 Twikit 仍为 active healthy primary；截至 02:51:30Z 累计观察 182 条推文（16 条新增、166 条重复），轮询延迟 1,769 ms，`fallback_count=0`。该进程快照未暴露 List freshness，完整 List 轮转仍未验证。
- `verified` 远端本轮服务 active/enabled；`espn-f1` 的数据库间隔为 3600 秒，最近一次失败仍为 01:58:37Z，重启后未见新的 ESPN 失败。此前 Twikit 快照（02:36:30Z）为 primary healthy、80 个成员、0/80、0 次完整轮转、最老未读成员 125 秒、0 回退、轮询 4423 ms；仅见预期的旧 List timeline 404 兼容提示。
- `verified` 远端数据库此前（02:38Z）计数为 3494 Contents、2540 Stories、2622 Claims、2622 Story-content links、51 Story-event links；重复 Story-content links、孤立 Story 和 `relevant=1` 未关联 Content 均为 0。`relevant=NULL + enrichment_json={}` 待处理行仍为 0。`/api/stories?section=latest&limit=20` 三次 localhost 样本为 423–435 ms。
- `verified` 迭代 014 部署后，远端 Latest 50 中 Milwaukee Mile/RAV4/Civic/Super Duty 标记项为 0（部署前 3）；数据库数量未改变，未删除历史证据。
- `verified` 迭代 015 的远端 Latest 50 保留 38 个已存泛化中文标题；将同一批 50 个 `title_en` 通过已部署 deterministic heuristic 回放后为 32 个泛化标题。该实验只影响未来摄取，不回写历史 Story。
- `verified` 迭代 015 后数据库为 3,510 Contents、2,542 Stories、2,624 Claims、2,624 Story-content links、51 Story-event links；重复关系、孤立关系、待处理 `relevant=NULL` 行均为 0。
- `verified` 当前远端数据库为 3,511 Contents、2,543 Stories、2,625 Claims、2,625 Story-content links、51 Story-event links；重复关系、孤立关系、待处理 `relevant=NULL` 行均为 0。
- `verified` 迭代 017 前 RSS 观测为 28/30：ESPN 持续 HTTP 403，NewsOnF1 在 02:59Z 出现一次读取超时；该证据随后通过应用路径复测（20.6 秒超时）支持本轮有限退避。
- `verified` 迭代 016 的本地真实 Web 烟测仍能打开 Today 与 Story 详情；没有前端代码改动。
- `verified` 迭代 017 部署后服务 active/enabled；NewsOnF1 仍启用且数据库间隔为 3600 秒。最新 Twikit 快照（03:15:27Z）为 primary healthy、184 条重复推文、0 新增、0 回退；完整 List 新鲜度仍未验证。
- `verified` 迭代 017 的最新生产数据库（03:17Z）为 3,513 Contents、2,543 Stories、2,625 Claims、2,625 Story-content links、51 Story-event links；相关内容无孤立链接，重复 Story-content links 为 0。
- `verified` 迭代 018 部署后服务 active/enabled；远端数据库（03:31Z）为 3,517 Contents、2,543 Stories、2,625 Claims、2,625 Story-content links、51 Story-event links，完整性查询仍为 0 重复/孤立关系。
- `verified` 迭代 018 后 Twikit primary healthy（03:29:16Z），94 条重复推文、0 新增、0 回退；固定远端 Latest 50 仍有 38 条历史泛化标题，未做历史改写。
- `verified` 迭代 018 的本地真实 Web 首屏/Story 详情和 `npm run typecheck` 通过；截图中明确暴露了上述泛化标题问题，未见应用错误。
- `verified` 迭代 019 部署后服务 active/enabled；两次直接 List timeline 读取各解析 94 条推文，`timeline_unverified` 状态出现在 `/api/health`，Twikit primary healthy、`fallback_count=0`。
- `verified` 迭代 019 的健康检查现在显式报告 `ISSUE-002`；远端仍有 30 个启用源、28 个健康源，数据库为 3,520 Contents、2,545 Stories、2,627 Claims、2,627 Story-content links、51 Story-event links，重复/孤立关系均为 0。
- `verified` 迭代 019 的本地 Web 首屏/Story 详情、截图、75 项本地测试、compileall 和移动端 typecheck 均通过；没有前端代码改动。
- `verified` 迭代 020 将 `f1-analysis` 间隔从 1200 秒改为 3600 秒；重启后数据库已持久化新间隔、源仍启用，观测窗口未出现新的该源失败。
- `verified` 迭代 020 的 Twikit primary 仍 healthy、直接 timeline 状态仍为 `timeline_unverified`、无回退；数据库完整性仍为 0 重复/孤立关系。
- `verified` 迭代 020 的本地/远端测试（77/57）、compileall、移动端 typecheck、真实 Web 首页/Story 详情和截图均通过。
- `verified` 迭代 021 的 Today 排序在不改写历史数据的前提下使用类别/状态权重；固定样本泛化标题 top-20 为 16 → 11，数据库重复/孤立关系保持 0，稳定 Latest API 延迟中位数为 429.31 ms（基线 429.16 ms）。
- `verified` 迭代 021 重启后服务 active/enabled，Twikit primary healthy、直接 timeline 为 `timeline_unverified`、94 条重复推文、0 fallback；本地/远程测试、compileall、移动端 typecheck 和真实 Web Story 详情烟测通过。
- `verified` 迭代 022 部署后服务 active/enabled；远端 Latest 100 的显式 IndyCar/Milwaukee/MotoGP/Formula E/NASCAR 标记卡从 1 降至 0，Twikit primary healthy（94 条观察、1 条新增、93 条重复、0 fallback），数据库完整性仍为 0 重复关系、0 孤立 Story、0 relevant-unlinked Content；完整 List 新鲜度仍为 `timeline_unverified`。
- `verified` 迭代 022 的远端全量测试 59 项、compileall、移动端 typecheck 通过；只改动确定性相关性边界，未调用 AI、未改写数据库、未新增来源请求。
- `verified` 迭代 023 部署后服务 active/enabled；Today top 20 的明显 promo 从 1 降至 0、top 100 从 10 降至 1，泛化标题分别为 10 → 9 和 75 → 72；数据库完整性仍为 0 重复关系、0 孤立 Story、0 relevant-unlinked Content。
- `verified` 迭代 023 的 Twikit primary 仍 healthy（94 条观察、0 条新增、94 条重复、0 fallback），直接 List freshness 仍为 `timeline_unverified`；30 个启用源中 28 个 healthy，ESPN 403 与 F1 Analysis 429 仍在 3600 秒退避；远端 60 项/本地 80 项测试、compileall、移动端 typecheck 和真实 Web 首页/详情烟测通过。
- `verified` 最终健康核验（2026-08-31T04:53:11Z）显示 Twikit 累计观察 282 条、0 条新增、282 条重复、0 fallback；服务仍 active，数据库最新计数为 3,526 Contents、2,550 Stories、2,632 Claims、2,632 Story-content links、51 Story-event links，重复/孤立关系仍为 0。
- `verified` 迭代 024 最终核验：服务 active/enabled；30 个启用源中 29 个 healthy，ESPN 仍为 HTTP 403/空 feed，F1 Analysis 在该观察点恢复 healthy；Twikit 观察 96 条、0 条新增、96 条重复、0 fallback，直接 List timeline 读取 1 次、96 条；数据库为 3,532 Contents、2,551 Stories、2,635 Claims、2,635 Story-content links、51 Story-event links，重复/孤立/relevant-unlinked 均为 0。
- `verified` 迭代 024 的本地/远端测试（82/66）、compileall、移动端 typecheck 和真实 Expo Web 首页/详情 DOM 烟测通过；详情正文已回退到保守中文表达，来源预览保持可读。
- `verified` 迭代 025 最终服务仍 active/enabled；30 个启用源中 29 个 healthy，ESPN 仍为空 feed/HTTP 403；Twikit primary 为 96 条观察、0 条新增、96 条重复、0 fallback，直接 List freshness 为 `timeline_unverified`；数据库为 3,535 Contents、2,553 Stories、2,637 Claims、2,637 Story-content links、51 Story-event links，重复/孤立/relevant-unlinked 均为 0。
- `verified` 迭代 025 的本地/远端测试（84/66）、compileall、移动端 typecheck 和真实 Expo Web 首页/详情 DOM 烟测通过；首条 Story 标题与导语已对齐为具体中文表达，未匹配项仍保留原始标题回退。
- `verified` 轮后 2026-08-31T05:56Z 复核发现 30 个启用源中 28 个 healthy：ESPN 仍为空 feed，TheJudge13 出现 HTTP 429；Twikit 仍为 healthy primary（384 观察、2 新增、382 重复、0 fallback），数据库增至 3,537 Contents，其余完整性仍为 0。该 429 仅记录为待观察信号，本轮不调整来源。
- `verified` 迭代 026 部署后服务恢复 active/enabled；Twikit primary 仍 healthy、0 fallback，直接 List freshness 仍为 `timeline_unverified`。远端只读回放确认实测文章/社交对现在会被归为同一 Story，生产数据库仍保留 2,558 Stories、2,642 Story-content links，重复/孤立/relevant-unlinked 均为 0。
- `verified` 迭代 026 的本地/远端测试（86/70）、compileall、移动端 typecheck 和真实 Expo Web DOM 烟测通过；首页仍可见历史重复卡片，这是未执行历史合并的预期结果。
- `verified` 迭代 027 的固定 15 条真实事故/伤情标题回放消除了四类误判；本地/远端测试（86/70）、compileall、移动端 typecheck、真实 Expo Web 首页/详情 DOM 烟测和数据库完整性检查通过。最终服务 active/enabled，Twikit primary healthy、97 条最新读取、0 fallback；30 个启用源中 29 个健康，ESPN 仍为 HTTP 403。
- `unverified` AI quality, model cost, full-list X freshness after a complete rotation, and浏览器加载性能分布。

- `verified` Iteration 028 post-deploy health: service active/enabled; 30 enabled sources, 29 healthy (ESPN HTTP 403); Twikit primary healthy with 97 latest direct items, 0 new, 97 duplicates, zero fallback, and `timeline_unverified` freshness.
- `verified` Iteration 028 remote database: 3,556 Contents, 2,564 Stories, 2,650 Claims, 2,650 Story-content links, and 51 Story-event links; duplicate links/orphan Stories/relevant-unlinked Content were 0/0/0.
- `verified` Iteration 028 API medians from six sequential requests: Today 468.03 ms, Latest 471.56 ms, Developing 465.52 ms. Local Expo Web rendered the two specific cards and opened their Story detail; browser error/warn logs were empty.

- `verified` Iteration 029 post-deploy health: service active/enabled; 30 enabled sources, 29 healthy (ESPN remains the only enabled empty-feed error); Twikit primary healthy with 194 tweets observed (2 new, 192 duplicates), zero fallback, two direct 97-item reads, and `timeline_unverified` freshness.
- `verified` Iteration 029 remote database: 3,558 Contents, 2,565 Stories, 2,651 Claims, 2,651 Story-content links, and 51 Story-event links; orphan Stories, orphan Story-content links, and duplicate relation checks were 0/0/0.
- `verified` Iteration 029 API medians from six sequential requests: Today 471.492 ms, Latest 470.923 ms, Developing 466.325 ms. Local Expo Web rendered the specific Norris card and opened Story detail; browser error/warn logs were empty; mobile typecheck passed.

- `verified` Iteration 030 post-deploy health: service active/enabled; 30 enabled sources, 29 healthy (ESPN remains the only enabled empty-feed error); Twikit primary healthy with 94 tweets in the latest direct read, 0 new, 94 duplicates, zero fallback, and `timeline_unverified` freshness.
- `verified` Iteration 030 remote database: 3,568 Contents, 2,571 Stories, 2,657 Claims, 2,657 Story-content links, and 51 Story-event links; duplicate Story-content pairs, orphan Stories, and orphan Story-content links were 0/0/0.
- `verified` Iteration 030 API medians from six sequential requests: Today 476.580 ms, Latest 469.531 ms, Developing 476.911 ms. Local Expo Web opened a Story detail with title/lead/body/sources; browser error/warn logs were empty; mobile typecheck passed.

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

### ESPN failure-source backoff

Repeated ESPN failures were producing no content while the scheduler retried the feed every 600 seconds. The last two-hour log window contained repeated `ValueError` empty-feed failures and an HTTP 403, with no successful ESPN fetch. The source remains enabled, but its interval is now 3600 seconds so recovery remains possible while invalid requests fall by 6x. The registry regression, 68 local tests, 50 deployed tests, compile check, active service, and persisted database interval all passed. This is a bounded scheduling change; it does not claim ESPN coverage has recovered.

- **Commit:** `1fc6547 fix(sources): slow repeated ESPN failures`

### Interrupted enrichment recovery

One real F1LATAM Content had been committed before enrichment and Story attachment, leaving `relevant=NULL`, empty enrichment JSON, and no Story relation. The bounded recovery pass reuses the stored RawContent fields and deterministic enrichment without another fetch or live-model call. The row now has `relevant=1`, structured enrichment, one Story link, and a non-empty Story body; no relevant Content remains unlinked. This fixes the observed loss path while leaving the 872 explicit `relevant=0` non-F1 rows untouched.

- **Commit:** `ab5cf94 fix(ingestion): recover interrupted enrichment`

### Strong non-F1 context boundary

The live Latest 50 contained two Milwaukee Mile/Indy reports and one consumer-vehicle price story. Because body aliases such as McLaren/Honda were enough to make the old historical guard keep them, the shared boundary now hides only these four observed strong context markers unless the title explicitly anchors F1. The remote sample changed 3 → 0 with unchanged database counts; no F1-anchor regression failed.

- **Commit:** `54eb333 fix(relevance): reject observed non-F1 feed context`

### Observed headline alias and predicate coverage

The fixed remote Latest 50 sample contained 38 generic Chinese titles. The deterministic translator now recognizes the observed Ralf Schumacher, Liam Lawson, and Jack Doohan aliases plus seven corresponding headline predicates. Replaying the same 50 source headlines through the deployed code reduced generic output to 32 (76% → 64%). This is a future-intake improvement only: existing Stories remain unchanged, and live-provider accuracy/readability is not yet measured.

- **Commit:** `806dae8 fix(heuristic): cover observed headline verbs`

### NewsOnF1 timeout backoff

Problem: `verified` the remote application-path fetch blocked for 20.6 seconds and direct feed probes were slow/empty after a prior success.

Fix: `verified` changed only the NewsOnF1 scheduler interval from 1200 to 3600 seconds; the source remains enabled and no stored evidence was changed.

Result: `verified` local (72 tests), focused deployed tests (3), compile checks, active service, and persisted interval passed. `inferred` invalid-attempt opportunities over two hours fall from at most 6 to at most 2; the long-run coverage/recovery trade-off remains unmeasured.

- **Commit:** `d9bd053 fix(sources): back off unreachable NewsOnF1`

### Observed Japanese headline coverage

Problem: `verified` the fixed remote Latest 50 contained 38/50 generic Chinese titles, including Japanese F1 headlines with identifiable names, teams, an event, and explicit signals.

Fix: `verified` added only the observed Japanese aliases, the `イタリアGP` event spelling, non-ASCII alias matching, and bounded title outputs for title contention, upgrades, and performance/future signals.

Result: `verified` same-sample deterministic replay improved from 32/50 to 28/50 generic titles (64% → 56%). Local 73 tests, deployed 55 tests, compile checks, service health, and no-data-mutation checks passed. Live provider quality remains unverified.

- **Commit:** `56e9ed3 fix(heuristic): cover observed Japanese headlines`

### Direct List freshness state

The live process was successfully receiving direct List timeline results, but the old health payload remained empty because it only represented the member-rotation fallback. The reader now exposes direct reads as `timeline_unverified`, and the offline health check reports the remaining full-list coverage ceiling. This is an observability improvement only: request cadence, source priority, stored evidence, and AI usage are unchanged.

- **Commit:** `ee38bc7 fix(x-reader): expose direct List freshness gap`

### F1 Analysis rate-limit backoff

`f1-analysis` produced three HTTP failures in the preceding 24-hour journal window, including a 429. Its interval is now 3600 seconds while the source remains enabled for recovery; no new failure appeared immediately after restart. The change reduces invalid-attempt opportunities only and does not claim improved source coverage.

- **Commit:** `ef1747d fix(sources): slow repeated F1 Analysis rate limits`

### Spanish Grand Prix entity false-positive guard

The fixed Spanish-title replay contained one false `Spa-Francorchamps` entity caused by substring matching. ASCII alias word boundaries reduced that count to zero; the regression, full test suite, compile check, and mobile typecheck passed. No stored evidence was rewritten.

- **Commit:** `ff012de fix(heuristic): bound ASCII circuit aliases`

### Category-aware Today ranking

All 2,547 production Stories had the stored default importance value, so the Today top 20 was freshness-led and contained 16 generic-title cards. Read-time category/status weighting reduced that fixed sample to 11 generic cards and promoted higher-signal DRIVER/TECHNICAL/FIA items; no historical score or Story data was rewritten. The labelled importance benchmark and multilingual calibration remain open.

- **Commit:** `075fad3 fix(ranking): restore category-aware Today ordering`

### Broadcaster-brand non-F1 boundary

`@SkySportsF1` 的品牌文本让一条明确的 IndyCar/Milwaukee 直播宣传通过了 F1 标题锚点。共享边界现在只在锚点判断前移除观察到的 `SkySportsF1`/`Sky Sports F1` 品牌词；同一远端 Latest 100 样本从 1 条显式跨系列宣传卡变为 0 条，F1 标题和交叉报道回归保持通过。未删除历史证据。

- **Commit:** `a068cc0 fix(relevance): ignore broadcaster brand as F1 anchor`

### Social-promotion ranking guard

真实 Today 首页把一条 `@AUTOSPORT_web` 杂志宣传转发排在首位，固定 Today 100 中还有 10 条明显的社交/营销型标题。`story_score` 现在只对 `@` 开头且命中已观察宣传短语的标题乘以 0.75；普通社交新闻不受影响。部署后同一 Today 样本的明显 promo 从 top 20 的 1 条降为 0、top 100 的 10 条降为 1，数据库证据未改写。

- **Commit:** `5d49c37 fix(ranking): deboost obvious social promotions`

### Heuristic body language boundary

生产扫描发现 2,280/2,282 条 heuristic `FULLTEXT` 正文的 ASCII 字母占比至少为 25%，中位数 0.837；真实详情页因此把来源语言正文显示在中文 `正文` 区域。现在非 live 的 `FULLTEXT` 正文在写入和 API 展示边界都回退到保守中文摘要与覆盖说明，历史数据库不改写；live provider 正文保持不变。远端 Today API 的 100 条样本中，77 条非 live `FULLTEXT` 展示正文没有一条达到 25% 或 50% ASCII 阈值；来源预览仍保留。最终 20 次顺序请求的 Today 延迟中位数为 451.79 ms，较上一轮 441.78 ms 没有形成材料性回归。

- **Commits:** `d0a7990`, `3f1f145`, `e1a221e`, `bbd9d76`

### Observed English headline phrase coverage

真实 Today 100 仍有 76 条泛化中文标题（top 20 有 12 条）。四组已观察英文短语现在生成更具体的展示标题，并同步修复导语前缀；固定样本泛化标题降至 71 条（top 20 为 7），3,534 条生产 Content 标题的只读回放从 2,930 降至 2,922。历史 Story 和来源证据未改写。全量历史重解析的中间实验造成约 1.4 秒 API 延迟，已拒绝；最终四短语门控的 Today/Latest 中位数回到 463.22/460.48 ms。

- **Commits:** `fd7d82d`, `303bde6`, `fb5a976`, `c3cb995`

### Observed article/social duplicate protection

真实数据库中，RacingNews365 的 `power and influence` 文章与其 `@Racingnews365c` 转发被拆成两个 Story，且同时出现在首页。分类器之前返回 `RELATED_STORY/0.542`；现在只有同一独特短语、至少两个共享实体和足够标题重叠才返回 `SAME_STORY/0.99`。临时内存 attach 回放选择已有 Story，生产历史行未合并，因此旧卡片仍会显示。

- **Commit:** `09a3bf4 fix(stories): merge observed social article pair`

### Accident headline accuracy guard

真实生产标题回放发现启发式事故分支有四类可复现误判：默认填入“大奖赛”、把 `injured` 单独当事故、把 `hospital` 中的 `pit` 识别为策略、以及把 `by accident` 当碰撞。现在要求明确事故词，排除该习语；水上摩托事故不继承赛事上下文；未知主体使用中性 `F1`；`pit` 要求单词边界。固定 15 条真实 Content 回放中四项错误分别由 8/2/1/1 降至 0，显式荷兰大奖赛事故保持通过；未改写历史数据。

- **Commit:** `f638941 fix(heuristic): avoid invented race context for accidents`

### Verstappen silly-season headline coverage

The real Today 30-card sample contained 16 generic fallback titles, including two Verstappen headlines with the same stored generic title. A bounded `silly season` + Verstappen + deal branch now renders both as “马克斯·维斯塔潘新合同或令车手市场趋于平静”; the display gate applies without rewriting stored Stories. The fixed sample is 16 → 14 generic titles, API latency stayed ~0.46–0.47 s, and no provider call or source request was added.

- **Commit:** `9fa46b4 fix(heuristic): clarify Verstappen silly-season headlines`

### Norris contract headline coverage

The real Today 30-card sample contained two Norris/McLaren contract headlines with the same generic fallback title. Two exact phrase branches (`'dead' F1 driver market` and `interest from elsewhere`) now render concrete Chinese titles while the display gate avoids historical writes. The fixed sample is 14 → 12 generic titles; no provider call or extra source request was made. Local/remote tests, compileall, mobile typecheck, API checks, and real Expo Web Story-detail DOM smoke passed.

- **Commit:** `65b6f50 fix(heuristic): clarify Norris contract headlines`

### Lawson cross-source Story protection

Three real Stories represented one Liam Lawson/Red Bull `most challenging` event across GPToday, RacingNews365, and the X List. The previous stored-entity replay returned `RELATED_STORY/0.333`; a phrase-specific guard now recovers title entities and returns `SAME_STORY/0.99–1.0` while retaining two-entity and title-overlap gates. A transaction-rolled-back attach replay selected the existing Story; historic rows remain unchanged.

- **Commit:** `90c288a fix(stories): merge observed Lawson return pair`

### Multilingual Antonelli headline coverage

Problem: `verified` a real Today sample contained Portuguese and Italian Antonelli reports (with an English benchmark variant) whose concrete 2025/2026 difficulty context was hidden behind generic Chinese titles.

Fix: `verified` added one narrow deterministic branch requiring the Antonelli entity, both years, and an observed difficulty signal; the same predicate is used only by the existing historic display gate.

Result: `verified` the fixed 100-card replay reduced generic titles from 65 to 63, and two live cards now render `基米·安东内利将2025赛季困难转化为2026年争冠动力`. Remote tests, compileall, service health, database integrity, API sampling, mobile typecheck, and real Expo Web DOM smoke passed. No new source or AI call was made.

- **Commit:** `6295062 fix(headlines): clarify Antonelli 2025 to 2026 story`
- **Ceiling:** `unverified` broader multilingual headline accuracy, live-provider quality, and complete List freshness; this phrase family remains intentionally bounded.

## Rejected experiments

### Experiment 016 — Mixed-coverage body replay

10 real `MIXED` Stories all used the summary fallback. A read-only candidate replay surfaced available-source text, but every candidate included raw feed boilerplate and one included unrelated MotoGP text. Rejected; no code, schema, or production data changed.

### Experiment 025a — Broad historic title reparse

为修复历史泛化标题，API 曾对每条泛化 Story 重跑实体提取与启发式翻译；远端 Today/Latest 延迟从约 450 ms 上升到约 1.4 秒中位数，形成明确性能回归，已拒绝。最终只对四组已测短语门控重解析，延迟恢复到约 463/460 ms；没有生产数据改写。

第 26 轮没有新增拒绝实验；仅保留上述窄匹配护栏，未执行历史数据合并。

第 27 轮没有新增拒绝实验；事故标题修复通过固定回放和远端回归后保留，未执行历史标题回填。

第 28 轮没有新增拒绝实验；窄短语门控通过固定样本、远端测试与 DOM 烟测后保留，未执行历史标题回填。

第 29 轮没有新增拒绝实验；两个 Norris 合同短语门控通过固定样本、远端测试与 DOM 烟测后保留，未执行历史标题回填。

第 30 轮没有新增拒绝产品实验；实现中的一次缺失导入由本地测试即时发现并修正，最终远端测试与回放通过，未保留数据变更。

第 31 轮没有新增拒绝实验；意大利语变体测试暴露 `momenti difficili` 与显式 `2025` 标记的差异，护栏在提交前收紧。

第 32 轮没有新增拒绝产品实验；初始测试插入误用了其他函数的 `common` fixture，`NameError` 在本地测试中被发现并修正，未保留失败状态。

第 33 轮没有新增拒绝产品实验；精确 Audi 标题分支通过固定回放、远端测试和前端烟测后保留，未执行历史标题回填或数据合并。

## Needs user decision

Set a bounded daily AI budget, per-task token limit, and retry limit if live Chinese headline-quality experiments should proceed. Until then, no paid provider calls will be made.
