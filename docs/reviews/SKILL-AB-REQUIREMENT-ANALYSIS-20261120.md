# Skill A+B 独立重建：需求分析

本次继续新任务 `FEATURE-DESC-5755DD0F4FD2`，不改变此前已确认的 A+B 范围。原生 `advance-phase` 已将任务从需求确认推进 `requirement_analysis`，输入绑定真实确认 revision：`sha256:aa06e96293a689587e8b1f128da23394e94b1776c99338cff511ccac8de96d93`。

## 当前分析产物

新分析 revision：`sha256:a9e8a0057c7d9d0e9dad3f99be6e177dd498df638b854f2de6c1daae82579478`。需求确认负责的第 1～4、12 节逐字节保持一致；本阶段补充分析内容及变更记录。

新 DocRoot 为 `.p0/native-skill-ab-rebuild-20261117`，版本为 `V_SKILL_AB_REBUILD_20261117`。下列路径均位于本版本：

| 产物 | 相对版本目录的路径 | 本轮内容 |
|---|---|---|
| Requirement | `requirement/FEATURE-DESC-5755DD0F4FD2/requirement.md` | 四项功能、八条 BR、两条 CR、八条 AC、四条 TR；补充对象/状态/恢复语义 |
| 依赖影响 | `module/COMMON_DEVELOP_DEC_INTEGRATION/rebuild-analysis-impact.md` | 四条 TR 分别关联依赖、影响面、禁止副作用及重新验证责任 |
| 跨模块边界 | `module/COMMON_DEVELOP_DEC_INTEGRATION/rebuild-cross-module-boundaries.md` | 三 Provider 输入、输出、权威、拒绝、并发及部分失败责任 |
| 验收映射 | `requirement/FEATURE-DESC-5755DD0F4FD2/analysis-acceptance-map.md` | 八条 AC 的可建立前置状态、观察结果、正反向场景和后续阶段责任 |
| 流程增量 | `module/_flows/SKILL_AB_REBUILD/changes/FLOW-CHG-SKILL-AB-REBUILD-ANALYSIS-001.yaml` | 可重放的新流程增量，保留高层六步及失败分支，不替代原生十阶段 |
| 流程预览 | `module/_flows/SKILL_AB_REBUILD/generated/` | 使用 Provider 自身 replay/renderer 重新生成 YAML 和 Markdown，状态仍为 PROPOSED |
| 当前执行说明 | `requirement/FEATURE-DESC-5755DD0F4FD2/execution-plan.md` | PLAN-SKILL-AB-REBUILD-R03；绑定真实确认输入并补齐本阶段输出路径 |

新 DocRoot 的 `docs/module/` 另登记四份需求分析模块基线，用于流程链接及 Owner 功能归属检查；它们不修改上游 Provider，也不表示后续模型或设计通过。

## 追踪与来源

四条 Trace 已正式同步到当前 Requirement 摘要，分别登记实际存在的 dependency-impact 与 cross-module 文档锚点。产品实现覆盖状态保持 `PENDING`，没有预填业务模型、设计、Test Case 或实现批准。

当前阶段尚未发布前，Owner 直接编写其新追踪文档引用，未修改历史签署事实。`task_plan.json` 的当前阶段范围已列出实际文件；原生允许范围不按目录前缀隐式展开，首次 finish 请求因此被拒绝。补齐确切文件范围并重新执行实际 Task 校验后正常完成 Owner attempt，拒绝回执保留。

- `EVD-000009`：分析初版来源 Bundle，包含分析正文、追踪、影响/边界、验收映射、流程及模块基线；其中计划对应首次精确路径补齐前的版本。
- `EVD-000010`：当前 Requirement immutable SNAPSHOT。
- `EVD-000014`：补齐精确输出路径后的当前计划 SNAPSHOT，是当前计划的确切字节。
- `EVD-000011`、`EVD-000012`、`EVD-000015`：本轮实际需求、带链接的流程和当前 Task 校验命令 Evidence。

BusinessModelAgent 正式提交前，原生证据政策先后拒绝缺少模型用途及代码/设计/配置用途的表单；两次失败回执均保留，没有生成失败请求对应的 Review，也未改变 Owner 文档。审核者核实 Requirement §6.5 的实际对象/生命周期后，通过官方 snapshot-register 为同一字节的 `EVD-000010` 增加 `model_ref` 用途，保留 `requirement_ref` 主类型；其含义仅为本阶段分析模型输入。随后读取现有三个脚本，捕获与原文件摘要相同的只读副本，登记 `EVD-000018`～`EVD-000020` 作为实现可行性依据，`EVD-000021` 保存完整准则证据预检。直接引用项目脚本曾被路径政策拒绝，故使用审核目录的真实副本，保留源路径、复制前后及副本摘要，没有放宽原生路径政策。

这些证据不代表本阶段开发输出、代码测试通过或后续业务模型/设计批准。`EVD-000016`、`EVD-000017` 和失败回执继续保留，以记录实际审核过程。

## 验证与审核

需求 analysis 校验、流程 schema/实际模块链接校验及原生 Task 校验均通过。原生审核输入预检已解析真实的影响锚点、跨模块锚点及可重放流程，不再仅引用未经 replay 的预览文件。

本阶段只补充需求分析资料，没有修改集成实现或执行工程测试；上一阶段的 82 项适配器回归保持其原记录范围。既有 407 个历史 Task 文件和此前完整交付 ZIP 的 SHA-256 均未变化。

四类隔离审核已分别正式提交，每类完整 profile 共用一个 binding、覆盖本轮八条 Assertion；实际 Review/Evidence 写入串行执行，未由 Owner 代签。

| 独立 Reviewer | Review | 完整准则数 | 本角色 Assertions | 新审核 Evidence |
|---|---|---:|---|---|
| BusinessModelAgent | REV-000002 / PASSED | 13 | 8 / 8 VERIFIED | EVD-000016～000021；EVD-000010 增加分析模型用途 |
| TestDesignAgent | REV-000003 / PASSED | 6 | 8 / 8 VERIFIED | EVD-000022 |
| ImpactAnalysisReviewAgent | REV-000004 / PASSED | 7 | 8 / 8 VERIFIED | EVD-000023 |
| CrossModuleIntegrationReviewAgent | REV-000005 / PASSED | 9 | 8 / 8 VERIFIED | EVD-000024、EVD-000025 |

总计 **32 / 32 当前分析审核 Assertions VERIFIED**，未登记未解决 Issue。影响审核保留其首次检查 8 项的原始核验记录，并在提交前补充全部 14 项保全核验；未改写旧回执。RC-IMP-007 的图化裁剪条件未触发：没有使用旧 DERIVED 图排除影响范围，后续若使用图裁剪仍需正式传播路径证据。

跨模块审核的 `EVD-000024` 是当前真实边界文档的不可变 SNAPSHOT，官方去重登记 `diagram_ref` 与 `design_ref` 用途，依据是现存跨模块输入/输出映射与交接/恢复契约。它没有创造正式 Design 或实现批准。`EVD-000025` 保存该 Reviewer 本人的独立报告和核验记录。

## 原生定稿与下一入口

官方 `long_task.py finalize-phase` 已成功产生：

- StageOutcome：`SO-FEATURE-DESC-5755DD0F4FD2-REQUIREMENT_ANALYSIS-I001`，`PASSED`。
- 最终事件：`TE-000025` / `STAGE_OUTCOME_FINALIZED`，真实时间 `2026-11-20T00:24:47+08:00`。
- 当前阶段仍为 `requirement_analysis`，Task 总体为 `PARTIAL`。
- 定稿后原生 Task 校验 `PASSED`，0 errors、0 warnings、0 open issues；Evidence 校验 `PASSED`，25 条登记记录。
- `wk.py next` 返回 `ADVANCE_READY`；下一可执行动作是正式 `advance-phase`，按计划进入 `business_model`，本轮尚未推进该阶段。

Owner 发布输入 14 份、历史 Task 文件 407 份及上一份独立重建 ZIP 再次复算均未变化。旧 ZIP SHA-256 保持 `2f7074c286f6032ad5c0f4e8f33158c22c5b227fca3c085bcac528fb02cf182a`。原生校验回执为审核目录的 `30`～`34` 文件，保全结果为 `post-review-preservation.json`。

本阶段单独归档至 `.p0/skill-ab-analysis-delivery-20261120/skill-ab-requirement-analysis-20261120.zip`，包括当前新 DocRoot、独立重建和本轮审核回执及本报告。逐文件清单保存在 `ANALYSIS-MANIFEST.json`，交付包摘要和完整性结果保存在同目录 `delivery-check.json`。这是新独立任务的分析快照，保留原环境绝对路径作为历史回执；解压本身不意味着在另一环境自动恢复执行，也不是原 R06 包恢复。

实际命令、输入保全、Owner attempt、发布及独立审核回执位于 `.p0/skill-ab-analysis-audit-20261119/`。本轮跨越 11 月 19 日夜间至 20 日，原生命令时间戳保留其真实值。

需求分析通过仅形成后续业务模型的输入，不构成 Design 批准、实际代码完成、真实双源成功或产品 Release。项目 P0 仍为 `BLOCKED`。
