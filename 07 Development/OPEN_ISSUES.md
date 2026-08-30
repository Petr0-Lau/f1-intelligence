# 未解决问题（Open Issues）

## 尚未验证的产品证据

外部用户研究、留存率、付费意愿和生产运行成本目前不可用。这不阻碍面向个人/早期用户的 V1，但会阻碍任何关于产品市场匹配或商业就绪的声明。

## Agent-Reach 运行时

本地开发机使用 Python 3.9.6，未安装 Agent-Reach CLI；Agent-Reach 1.5.0 要求 Python >=3.10。服务器已使用 Python 3.12、Twikit 2.3.3 和已有 Agent-Reach `twitter` CLI 部署 X Reader。2026-08-31 已验证旧的 Twikit `ListLatestTweetsTimeline` 请求返回 404，但通过当前可用的认证 List-members 请求加轮转账号时间线，主路径已实际读到新推文且未回退。完整私有 List 的长期覆盖率与新鲜度仍未验证，受 X 限流约束，详见 `docs/agent/AUTO_DISCOVERED_ISSUES.md`。

## 基础设施

PostgreSQL、pgvector、Redis 和 Docker 不可用。SQLite 是本地 V1 运行时；部署规模验证仍开放。

## AI Provider

服务端 OpenAI-compatible Provider 适配器已实现，并由本地 HTTP 契约测试覆盖。MiniMax `MiniMax-M3` 已配置在被忽略的本地 `.env` 中；一次真实调用和一次单条摄取返回过 `provider_status=live`。全 Feed 实时质量、成本、限流、Provider 节流时的重试行为和生产运维仍未验证。普通摄取只增强新 Content。

## 编辑 Provider 质量

事实包优先的分阶段接口、来源绑定提取和失败关闭审计已实现并通过本地测试。当前多来源研究指独立提供的 Feed 记录；Provider 不会自动调用外部搜索。相似度检查采取保守策略，在来源结构不可用时阻止发布。没有声称实时 MiniMax 生成的文章已经通过人工编辑审查。

## 回退编辑质量

当来源标题缺少受支持的模式时，确定性翻译器可能生成准确但通用的中文标题。72 个标题的匹配 Fixture 已达到 V1 规模门槛，但实时结构化翻译 Provider 和更大范围的人工审查翻译集仍待完成，以提升编辑质量。

## Story 匹配基线

36 个案例的 Fixture 在已审查标签集合内通过 36/36，并包含明确的歧义许可。系统仍优先保证错误合并安全，而非追求召回率。最终真实样本没有标记为矛盾的配对，因此矛盾处理由聚焦的合成回归覆盖，而不是实时证据。部分高度相关的报道仍会被保守拆分，通用中文回退标题仍是编辑质量上限。

## Story 正文与文章提取

正文流水线已使用有界公开页面提取和明确的 `AVAILABLE`/`RSS_ONLY`/`BLOCKED`/`FAILED` 状态实现。RSS-only 正文有意保持受限，不能声称是完整文章。所有注册表来源的完整正文覆盖率、保留/许可批准以及实时生成正文的人工检查仍未验证。

## 抓取节奏

当前启动调度器已经存在：它按短间隔唤醒，并依据每个来源的 `fetch_interval_seconds` 判断是否到期。服务器已验证单进程 user-systemd 运行、失败回退和数据库备份；仍待验证长期节奏、长期恢复策略以及调度器与外部 Worker/队列之间的运行策略；在部署需求证明必要前，不扩展为分布式调度。

## 相关文档

[[PROJECT]] · [[V1_ACCEPTANCE]] · [[ROADMAP]] · [[SOURCE_AUTHORING]] · [[AI_PIPELINE]] · [[STORY_ENGINE]] · [[OPERATIONS]] · [[DEVLOG]]
