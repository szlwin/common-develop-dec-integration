# P0 项目验收对账 — 2026-11-10

## 结论

本地原生任务 `FEATURE-DESC-2BBDB1275425` 已完成并归档；项目真实双源验收仍为 **BLOCKED**。当前缺少可由适配器消费的两份独立 Design 批准及其 Binding。真实双源 Provider、Java/JUnit、Binding 链在前置条件处停止，本次未执行正向运行。

P0 范围沿用 [A+B 必做、C 可选、D 独立](../P0-skill-scope-governance-20261025.md)。本次核查覆盖当前仓库 `.p0` 中的原生任务、Binding/Gate/运行报告候选，以及相邻固定 checkout 中的任务目录；结论不表示其他机器或外部服务中不存在补充材料。

## 1. 原生任务与来源审批

当前任务目录为 `.p0/native-doc-pm/version/V_P0/task/FEATURE-DESC-2BBDB1275425`。已安装 `common-develop-opt` 与固定源码 `b26715f6779b373b4f840b519ba9725fed5d789a` 中的官方 `long_task.py validate` 均返回 `PASSED / COMPLETED`、0 errors、0 warnings。当前校验记录无开放问题。

官方 `task-events --event-type STAGE_OUTCOME_FINALIZED --limit 15` 查询返回十条阶段 finalized 记录，其中：

| 事实 | 官方查询结果 |
| --- | --- |
| Skill Design Finalization | `TE-000250` |
| Skill Design StageOutcome | `SO-FEATURE-DESC-2BBDB1275425-DESIGN-I006`，`design/PASSED`，Producer `DesignAgent` |
| Skill Design Revision | `DESIGN-SKILL-AB-R06@bm-p0-dual-source` |
| Design Outcome Evidence | `EVD-000061`、`EVD-000063` |
| Completion Finalization | `TE-000372`，`SO-FEATURE-DESC-2BBDB1275425-COMPLETION_VERIFICATION-I006` |
| Completion Revision | `COMPLETION-VERIFICATION-AB-001@0f5288f6ad151119f9e423c8ef7e36c9e5087ba2` |

这证明当前任务存在真实的原生 finalized 记录。独立 Reviewer 的执行授权与隔离仍由原生 Host 负责，本次只读对账没有重新认证 Reviewer 身份。

通过 `evidence.py show --evidence-id EVD-000061` 查询，Design Evidence 为 `design_ref / BUNDLE`，摘要为 `2234412635bcd11b753992bf4e466f199d08a812301b279d5f2d0fcd60cfdf98`，包含八个已登记成员。`EVD-000063` 是 `command_ref`。

现有双源入口 [check_dual_source_binding.py](../../scripts/check_dual_source_binding.py) 同时要求：

- 原生 `output_revision` 等于 `sha256:<被审查来源的实际内容摘要>`。
- Outcome 绑定的 Scope Evidence 为 `design_ref / SNAPSHOT`，快照是 `common-develop-dec/review-scope/v1` JSON，明确 Task、来源类型和来源 SHA。
- Skill 与 DEC 来自不同原生 Task，各有当前有效的 Design/PASSED、Requirement Trace 和来源审批。

因此当前 R06 批准无法直接用于双源入口：Revision 不是内容寻址格式；Outcome 也没有该入口要求的 Scope SNAPSHOT。Bundle 的不可变性并不改变其与当前消费契约不兼容的事实。

另外核查了本地任务 `FEATURE-DESC-DAE4FAB5F9F4`、`FEATURE-DESC-FF4D36244366`，以及固定 opt checkout 的 `FEATURE-DESC-57DD7BDB35D4`；它们的官方 finalized 查询均为 0，未提供第二个 DEC Design 批准。在本次检查范围内也未找到可用的双源 Binding 和真实 DEC Gate。

## 2. 集成证据复核与运行门禁

| 检查 | 本次结果 | 能证明的范围 |
| --- | --- | --- |
| 适配器单元与负向回归 | 60 tests，`OK` | 当前适配器回归通过 |
| `check_p0_evidence.py --output .p0/self-orchestrated-output` | exit 0；11 command records、5 Artifact types | 已有 DEC fixture 报告、日志摘要和血缘检查通过 |
| `check_p0_evidence.py --output .p0/dec-full-fixture-output` | exit 0；11 command records、5 Artifact types | 已有完整 DEC fixture 证据检查通过 |
| 对上述两个目录分别运行 v2 evidence checker | 均 exit 1：`v2 two-native-source Runner result missing` | 历史 fixture 证据不能用作真实双源验收 |
| 新一轮真实双源 Provider / Java / JUnit / Binding | 未运行，前置条件 BLOCKED | 没有本轮 native-positive 成功结论 |

两份历史 fixture 数据集中的 `nativeP0Approval` 均为 `BLOCKED`，`productReleaseReady` 均为 `false`。本次没有重跑历史 Provider 或 JUnit；60 个 Python 测试不能替代真实双源运行。

固定 DEC checkout HEAD 为 `4fb21242498746365c201fdf2a7fd8052f3a122a`，固定 opt checkout HEAD 为 `b26715f6779b373b4f840b519ba9725fed5d789a`，两者本次 Git status 均为空。

本地原始查询回执及其 SHA-256 位于 `.p0/acceptance-audit-20261110T232754/README.md`。该目录包含阶段 finalized 查询、Design Scope 查询、checkpoint 校验、两份 fixture 校验及两份 v2 拒绝日志。它是本地审计回执，未纳入 Git 跟踪；原生任务、归档和运行数据也主要保存在本地 `.p0`，仅 checkpoint 登记文件已纳入跟踪。

## 3. 归档、checkpoint 与状态同步

官方 `git_checkpoint.py validate --require-resolved` 返回 `PASSED`：

- ID：`CP-V_P0-FEATURE-DESC-2BBDB1275425-COMPLETION-VERIFICATION-006`。
- 唯一 commit：`d461c50a5bbe49af6b154add17f5fdbdb0a989fd`，分支 `codex/archive-p0-checkpoint`。
- 绑定 StageOutcome：`SO-FEATURE-DESC-2BBDB1275425-COMPLETION_VERIFICATION-I006`。

原生文档归档 ID 为 `26cd39f73b2474785045f55585c6104dafb11578c51623ae6cb64861ec8fe867`。`merge_docs.py status` 列出已应用的 `FLOW-CHG-P0-DUAL-SOURCE-R01` 与 `ARTMERGE-V_P0-COMMON_DEVELOP_DEC_INTEGRATION-7a5ed5caa909`。这些结果确认任务交付状态，不提供两来源 native-positive 批准。

README 与 [验收台账](../P0-acceptance.md#current-acceptance-20261110) 已分别记录本地任务完成、项目 P0 阻断及产品发布状态。历史记录保留其当时的结论。

## 4. 后续执行顺序

1. 为 Skill 来源建立正式的内容摘要 Revision 与 Scope SNAPSHOT，并经原生生命周期和独立 Reviewer 审核。现有 finalized 记录保留；若选择重开原任务，需按原生规则评估下游失效并重验。
2. 为固定 DEC canonical YAML 准备另一个原生 Task，完成对应需求与 Design 审核、内容摘要 Revision、Scope SNAPSHOT、Requirement Trace 和 finalized Design/PASSED。
3. 以两份真实批准的 Event、Outcome、Scope、SHA 生成 Binding 和 DEC Gate，运行双源预检。预检通过后才执行完整三 Provider、Java/JUnit、Binding 链及执行后原生来源复核。
4. 运行 v2 evidence checker，补充当前 Skill 生命周期、独立 Review 与集成证据的项目级验收，再更新 P0 结论。产品 Release D 继续独立判定。

上述 Design 审批材料当前仍缺失。后续补充执行已为 Skill 与 DEC 分别创建独立 Task，完成两份需求确认和隔离 Review；用户批准的四处追踪引用修复已执行；需求分析 R01 的独立 Impact Review 提出验收映射 P1，Owner 已正式重开并发布 R02，四类隔离复核均通过，问题已关闭；两份 R02 已 finalized 并推进业务模型。两份业务模型 R01 的 Owner 已通过并发布，[两处模型引用登记](P0-CONTENT-BUSINESS-MODEL-TRACE-REPAIR-20261111.md)已按本次明确授权执行，四类模型阶段隔离审核现已全部通过并 finalized（Skill `TE-000059`、DEC `TE-000052`），两任务已推进 Design。Skill 冻结源实际只有 13 行索引，完整原字节候选与[来源纠正及上游重开方案](P0-SKILL-FULL-SOURCE-CORRECTION-20261111.md)已通过隔离方案审查，待来源边界决定；DEC 来源不受影响。详见 [追踪修复记录与当前回执](P0-CONTENT-APPROVAL-TRACE-REPAIR-20261110.md)。没有创建替代 Design 审批、修改已完成的原任务账本或启动公共 CI。

## 可复核命令

在 integration 仓库根目录执行，`OPT_ROOT` 指实际 common-develop-opt Skill 目录，内含 `scripts/long_task.py`：

```sh
OPT_ROOT=/Users/shazhoulin/.codex/skills/common-develop-opt
TASK_DIR="$PWD/.p0/native-doc-pm/version/V_P0/task/FEATURE-DESC-2BBDB1275425"
python3 "$OPT_ROOT/scripts/long_task.py" validate -g ProjectManagerAgent --task-dir "$TASK_DIR" --json
python3 "$OPT_ROOT/scripts/long_task.py" task-events -g ProjectManagerAgent --task-dir "$TASK_DIR" --event-type STAGE_OUTCOME_FINALIZED --limit 15 --json
python3 "$OPT_ROOT/scripts/evidence.py" show -g ProjectManagerAgent --task-dir "$TASK_DIR" --evidence-id EVD-000061
python3 "$OPT_ROOT/scripts/git_checkpoint.py" validate -g ProjectManagerAgent --task-dir "$TASK_DIR" --require-resolved --json
python3 scripts/check_p0_evidence.py --output .p0/dec-full-fixture-output
python3 scripts/check_dual_source_positive_evidence.py --output .p0/dec-full-fixture-output
python3 -m unittest discover -s tests
```

其中 v2 fixture 检查的预期退出码为 1；这是对 fixture 不得升级为 native approval 的边界验证。
