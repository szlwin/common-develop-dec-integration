# Skill A+B 独立重建 — 2026-11-19

本记录对应用户授权的新任务重建。任务于 2026-11-17 初始化，2026-11-19 补齐需求、计划与新来源。没有恢复或替换 R06 原包，没有继承任何旧任务的批准。

## 新身份与产物

- DocRoot：`.p0/native-skill-ab-rebuild-20261117`。
- 版本：`V_SKILL_AB_REBUILD_20261117`。
- Task：`FEATURE-DESC-5755DD0F4FD2`，`NEW_REQUIREMENT / STANDARD_FEATURE_FLOW`。
- Requirement：`REQ-SKILL-AB-REBUILD-001`，四项功能、八条 AC、四条新 Trace。
- Requirement revision：`sha256:aa06e96293a689587e8b1f128da23394e94b1776c99338cff511ccac8de96d93`。
- 阶段计划：十个 canonical 阶段，Owner、Reviewer、依赖、允许范围、验证、预期产物和停止条件齐备；`TDD` 保留为 development 内嵌门禁。
- 当前计划说明：`PLAN-SKILL-AB-REBUILD-R02`。首次发布前为新 Review 补齐 Trace 映射，R01 快照保留；没有补造已批准的下游输入 revision。
- 流程：新 `FLOW-SKILL-AB-REBUILD`，六个步骤和三个失败分支，状态 `PROPOSED`，未声称模型/设计批准。

canonical 文件位于新 DocRoot 的 `version/V_SKILL_AB_REBUILD_20261117/`：

| 产物 | 路径 |
|---|---|
| Requirement | `requirement/FEATURE-DESC-5755DD0F4FD2/requirement.md` |
| 静态阶段计划 | `task/FEATURE-DESC-5755DD0F4FD2/task_plan.json` |
| 执行与验收分配说明 | `requirement/FEATURE-DESC-5755DD0F4FD2/execution-plan.md` |
| 来源清单与十四份原字节快照 | `requirement/FEATURE-DESC-5755DD0F4FD2/sources/` |
| 结构化流程草案 | `module/_flows/SKILL_AB_REBUILD/generated/SKILL_AB_REBUILD_flow.preview.yaml` |

## 本轮证据与发布

`EVD-000001` 捕获本轮审计、所选当前源码、初版计划、流程与实际检查日志；`EVD-000002` 是新 Requirement 的 immutable SNAPSHOT；`EVD-000004`～`EVD-000006` 是三项实际原生验证的 typed command Evidence；`EVD-000007` 捕获首次发布前补齐四条 `PENDING` Trace 映射后的当前计划与说明，替代 `EVD-000001` 中初版计划的当前用途。

首次 finish 请求因缺少完整 typed command results 被原生拒绝；捕获实际命令证据后重试成功。首次 publish 请求因未登记当前 Review Assertions 被拒绝；按公开命令初始化本轮新 Trace、关联八条 AC 并创建新 Assertion 后正式发布。拒绝回执保留，没有删除事件或伪造通过。

`EVD-000003` 是首次 finish 请求已实际运行并捕获的校验命令，未作为最终 Owner 结论的替代证据。所有 Evidence ID 只在新 Task 内有效，不能与旧任务同号证据混用。

## 校验与历史边界

- Requirement confirmation：有效，0 errors、0 warnings，无未展开占位符。
- 新 Task 结构及流程 schema：通过。
- 当前适配器回归：82 tests，OK；不代表真实 native-positive 或产品 Release。
- Evidence Registry：发布时七条记录有效。
- 创建新任务前捕获的 407 个历史 Task 文件：逐字节摘要对比无变化。

原生查询/拒绝/发布回执、实际命令及来源完整性记录位于 `.p0/skill-ab-rebuild-audit-20261117/`。新任务、来源快照与回执只保存在本地，没有上传公共服务。

## 审核与后续边界

隔离 `RequirementAnalysisAgent` 已独立提交 `REV-000001 / PASSED`，八条本轮 MANUAL_REVIEW Assertion 全部 `VERIFIED`；新增 Reviewer Evidence 为 `EVD-000008`。审核对象为当前需求确认及静态阶段计划的完整性，不表示八条产品 AC 已实现。审核报告位于 `.p0/skill-ab-rebuild-audit-20261117/independent-review/review-report.md`。

随后通过公开 `long_task.py finalize-phase` 正式结束本次需求确认：

- StageOutcome：`SO-FEATURE-DESC-5755DD0F4FD2-REQUIREMENT_CONFIRMATION-I001`，`requirement_confirmation / PASSED`。
- Finalization Event：`TE-000011`。
- 输入 revision 与已发布 Requirement 摘要一致，未修改审核对象。
- 原生 Task 校验：`PASSED`，0 errors、0 warnings、0 open issues；任务整体仍为 `PARTIAL`。
- Evidence Registry：八条记录全部有效。
- 下一原生动作：`ADVANCE_READY / long_task.advance-phase`，推进后进入 `requirement_analysis`；本次没有执行推进或后续阶段。

当前计划原字节 SHA-256 为 `8e1624c0a4d5a97402e79fdcfee6678dbe1104f858ede7470072ae7641dd970d`。计划的下游空 revision 及四条 `PENDING` Trace 如实保留；本轮审核没有把它们改写为下游批准。

本次目标是重建可审核、可继续的新输入，不是执行后续全部十阶段。后续需求分析必须复核新 Trace 并补齐影响/跨模块文档，绑定真实的需求、模型、设计和测试来源；静态阶段计划不冒充未来 ImplementationPlanAgent 的实现计划。尚未形成新的 Skill Design 批准或本轮真实双源成功运行，项目 P0 继续 `BLOCKED`；产品 Release 独立判断。

## 本地重建快照

已导出 `.p0/skill-ab-rebuild-delivery-20261119/skill-ab-independent-rebuild-20261119.zip`，包含新 DocRoot、Requirement/计划/来源快照、原生事件/Evidence、隔离审核和执行回执。103 个文件均经逐项 SHA-256 与 ZIP CRC 校验；归档共 256,263 字节。

ZIP SHA-256：`2f7074c286f6032ad5c0f4e8f33158c22c5b227fca3c085bcac528fb02cf182a`。

目录内 `REBUILD-MANIFEST.json` 与 `delivery-check.json` 提供逐文件清单和导出核验。该包是本轮重建的快照，不是原始 R06 ZIP。历史命令和绝对环境路径按原样留存，解包本身不意味着自动恢复执行或取得新授权；继续执行前需复核原生状态与当前输入。
