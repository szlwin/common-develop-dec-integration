# 两来源内容审批的追踪登记修复记录

## 当前结果

2026-11-11：用户明确批准本次四处数组修复后，两份 Task 均已完成引用登记，并成功发布需求分析 R01。独立 Impact Review 随后各登记一个 P1（`ISSUE-MR-0001`）：缺少逐影响路径的验收与证据映射。Owner 已按原生 `reopen-phase` 返修，补充 `acceptance-verification-map.md`，执行需求校验和适配器回归，并正式发布 R02。随后四类隔离 Review 均正式通过，各自 P1 已经独立验证并关闭。两份 R02 已正式 finalized，并推进到 `business_model`。

两份需求确认此前均经五项 Criterion 隔离审核通过，各有 `REV-000001`，并完成正式 `finalize-phase` 与 `advance-phase`。本轮需求分析 finalized 只证明当前阶段通过，不代表后续 Design 审批完成。

| 来源 | 独立 Task | 确认 revision | 需求分析候选 | 冻结来源 SHA-256 |
| --- | --- | --- | --- | --- |
| Skill | `FEATURE-DESC-0E1A457FD3F8` | `REQCONF-SKILL-CONTENT-R02` | `REQANALYSIS-SKILL-CONTENT-R02` | `2ba419047445596c037b3c0ac368352a11556ac256af33f9adcb89f7218b1139` |
| DEC | `FEATURE-DESC-C3507DA12485` | `REQCONF-DEC-CONTENT-R01` | `REQANALYSIS-DEC-CONTENT-R02` | `a6961def87860d3cc1a7ecd1c67595b857b664b7077dc527207d9556610e1660` |

DocRoot 分别为仓库 `.p0/native-skill-content-approval`、`.p0/native-dec-content-approval`，版本均为 `V_P0_HANDOFF`。Skill 来源是原任务 R06 正文的原字节副本；旧 generated 预览仍标注 R05，未用其替代。DEC 来源是固定提交 `4fb21242498746365c201fdf2a7fd8052f3a122a` 的十份 canonical YAML 原字节副本。

## 可复现的原生工具缺口

安装技能的 `scripts/document_core/requirement_doc.py` 中，`parse_trace_sources` 将影响、后续模型与后续设计列解析成 `TraceSource.impact_refs/model_refs/design_refs`；但 `trace_item_from_source` 将相应引用数组初始化为空，`merge_traceability` 也不导入这些已解析引用。

声明协作模块后，正式同步会正确设置 `impact_required` 和 `cross_module_implementation_required`；`runtime/_core/review_inputs.py` 随后正确拒绝没有对应引用的需求分析候选。现有 `revalidate-traceability` 仅对 STALE/GAP 绑定当前 Review/Evidence 并更新覆盖状态，不能补充这些源事实引用。公开 CLI 清单中未发现添加此类引用的接口。

纯合成输入复现脚本为 `.p0/approval-preparation/reproduce_trace_sync_gap.py`，回执为同目录 `trace-sync-gap-reproduction.log`。它没有读取或修改真实 Task；非空的三种引用经合并后均为空。该复现只证明工具行为，不是任何审批证据。

修复前两份真实 Task 的发布命令及拒绝位置如下（仅供历史审计，旧 Attempt 不应重放）：

```sh
python3 /Users/shazhoulin/.codex/skills/common-develop-opt/scripts/long_task.py publish-artifact -g RequirementAnalysisAgent --task-dir "$PWD/.p0/native-skill-content-approval/version/V_P0_HANDOFF/task/FEATURE-DESC-0E1A457FD3F8" --attempt-id ATTEMPT-TASK-REQANALYSIS-HANDOFF-001-I002-A001 --evidence-id EVD-000005 --json
python3 /Users/shazhoulin/.codex/skills/common-develop-opt/scripts/long_task.py publish-artifact -g RequirementAnalysisAgent --task-dir "$PWD/.p0/native-dec-content-approval/version/V_P0_HANDOFF/task/FEATURE-DESC-C3507DA12485" --attempt-id ATTEMPT-TASK-REQANALYSIS-DEC-HANDOFF-001-I001-A001 --evidence-id EVD-000003 --json
```

## 已授权执行的受控修复

用户选择“允许本次受控追踪修复”后，以下四处数组变更已经执行。两份相应 `content-approval-impact.md` 说明依赖、输入输出、失败责任、禁止副作用和验收映射。条件 Reviewer 声明保留，没有移除协作模块。下表摘要是锁内核对的修复前摘要。

| 目标 | 受保护的当前 Trace 文档摘要 | Trace ID |
| --- | --- | --- |
| Skill Task | `ff44cf86f2bfee035dea566f2ec519fb6f58f7fcbb9567298e57b272ef2d5e17` | `TR-REQ-SKILL-CONTENT-001-001` |
| DEC Task | `e301607fa072fc1c24b604b24f14764b7952a05a97f76a99293dc31828275893` | `TR-REQ-DEC-CONTENT-001-001` |

对每个指定 Trace，仅将两个原本为空的数组改为：

```text
dependency_impact_refs:
  version/V_P0_HANDOFF/module/COMMON_DEVELOP_DEC_INTEGRATION/content-approval-impact.md#dependency-impact
cross_module_implementation_refs:
  version/V_P0_HANDOFF/module/COMMON_DEVELOP_DEC_INTEGRATION/content-approval-impact.md#cross-module-interface
```

Skill 影响文档摘要：`fd216146e0a12dabe849c6dc654fc81053ccd322e9fa85c8cb7d74218fe8f030`。
DEC 影响文档摘要：`f1d80e761f73bc84cfdd18c801c0646693b350131a52a15c4db090aec13bddcc`。

执行护栏：先暂停两个指定 Task 的所有写者，包括未使用公共锁的同步命令；获取原生 `document_core.persistence.task_writer_lock` 所用的同一排他锁（`cache/amend-phase.lock`），锁内重新读取、校验完整 Trace 摘要并保持锁直到替换完成。要求目标 Trace 唯一、原数组仍为空、源文档摘要和两个锚点存在。只修改上述事实引用数组；其他字段保持相同。保留修复前内容备份与前后摘要回执，原子写入。摘要或内容漂移、写者无法暂停或锁获取失败立即停止，不能覆盖并发变更。两个 Task 分别记录回执；第二项失败时不得掩盖第一项的已执行结果，也不得无条件重放。仅“先验摘要再原子替换”不足以消除读写间隙，因此不能取代上述单写者协调与锁内复核。

此修复不修改状态、需求摘要、验收项、Review、Attempt、StageOutcome 或事件账本；不改变 Skill 与 DEC 的源文件、固定 checkout 或技能安装代码。完成后仍必须重新运行原生 validate、publish、四个条件适用的需求分析独立 Review、finalize/advance，以及后续业务模型和 Design 的正式审核。

未来方案（不在本次四处数组变更的授权范围内）：后续若同一缺口阻止登记真实业务模型或设计引用，应另行列明具体 `business_model_refs` / `design_refs`、当前文档和 Trace 摘要及写入护栏。当前候选不请求对未知路径或未知摘要的批量预先授权。引用登记不能解释为审核通过，任何原生拒绝仍需正式修复。

## 当时需要显式确认的原因

当前 [common-develop-opt SKILL.md](/Users/shazhoulin/.codex/skills/common-develop-opt/SKILL.md) 要求：

> “Agent 不得直接打开或扫描任何项目运行时或 Skill 契约 `.json`/`.jsonl` 文件……包括修复、失败诊断和审计场景。……必须调用声明的查询脚本并使用其有界结果。”

现有入口不能登记所需引用，受控写入属于对这两个指定 Trace 的明确例外，已取得用户本次确认。之前对原任务 `EVD-000098` 的授权指向另一个 Trace，本次没有沿用或扩大该授权。后续查询继续使用官方有界接口。

## 方案只读独立审查

隔离 Reviewer 在执行前核实了同步源码缺口、两个唯一 Trace 的摘要、两份影响文档摘要与显式锚点，以及原生锁实现；单写者协调与锁内复核已纳入。该审查只针对修复方案，不是原生需求分析 Review。

执行脚本为 `.p0/approval-preparation/apply_authorized_impact_refs.py`。本地修复回执为同目录的 `skill-impact-repair-receipt.md`、`dec-impact-repair-receipt.md`，包含备份和前后摘要；其记录的修复后摘要分别是 `3c2db62f0ec518dfd4f19778ce3c9885120df5b115fe55b2c2591b21bc41fa16`、`86060c7a3638468395426cb311248fe240008baa3457d8938d3cc524afcdafb2`。这两项是修复时摘要，后续原生生命周期仍可能合法更新 Trace。

## 验收状态

需求确认完成时的官方查询回执：Skill 需求确认事件 `TE-000018`，DEC 需求确认事件 `TE-000011`。当时两份 Task 的 `long_task.py validate` 均为 `PASSED / PARTIAL`、0 errors、0 warnings，currentPhase 均为 `requirement_analysis`。该历史快照保存在 `.p0/approval-preparation/{skill,dec}-{validate,task-events}-current.log`；当前阶段以本文下方 R02 推进记录及实时官方查询为准。

两份需求确认已完成；两份 Design 批准、Binding 和真实双源 Provider/Java/JUnit 运行仍未完成。项目 P0 保持 **BLOCKED**，产品发布未作新判定。

## 2026-11-11 — R02 正式需求分析审核与推进

| 来源 | 原生 finalized StageOutcome | 当前阶段 | 独立 Review | 问题 |
| --- | --- | --- | --- | --- |
| Skill | `TE-000046` / `SO-FEATURE-DESC-0E1A457FD3F8-REQUIREMENT_ANALYSIS-I003` | `business_model` | Impact `REV-000003`、BusinessModel `REV-000004`、TestDesign `REV-000005`、CrossModule `REV-000006`，全部 PASSED | `ISSUE-MR-0001` CLOSED |
| DEC | `TE-000039` / `SO-FEATURE-DESC-C3507DA12485-REQUIREMENT_ANALYSIS-I002` | `business_model` | 同上四类，各自 Task 内的 `REV-000003`～`REV-000006`，全部 PASSED | `ISSUE-MR-0001` CLOSED |

Impact 的问题验证由新的授权隔离 Reviewer 完成，未由 Owner 关闭。旧 R01 拒绝历史保留。TestDesign 旧确认单曾因上下文变化被原生拒绝；Reviewer 重新 prepare、复核并提交了当前确认单，未改 metadata 绕过。后续业务模型与 Design 引用登记不属于已执行的四处数组授权。
