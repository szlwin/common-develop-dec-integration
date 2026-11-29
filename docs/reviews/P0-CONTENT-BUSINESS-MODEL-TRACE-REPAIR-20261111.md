# 两来源业务模型引用登记记录 — 2026-11-11

## 执行前事实与待处理项

Skill `FEATURE-DESC-0E1A457FD3F8` 与 DEC `FEATURE-DESC-C3507DA12485` 的需求分析 R02 均已完成四类隔离审核，各自 `ISSUE-MR-0001` 已关闭。正式 finalized 事件分别为 `TE-000046`、`TE-000039`，当前阶段均为 `business_model`。此前用户批准的四处影响引用登记已执行，见[原修复记录](P0-CONTENT-APPROVAL-TRACE-REPAIR-20261110.md)。

BusinessModelAgent 已为两个独立 Task 建立真实 `business-model.md`，描述来源审批的对象、身份、不变量、状态、错误和恢复；不重写 Skill A+B 或 DEC 订单支付模型，不增加产品行为。当前业务模型尚未经过本阶段正式独立 Review，也未 finalized。

| 来源 | Owner Attempt | 已发布 Outcome | 原生校验命令 Evidence |
| --- | --- | --- | --- |
| Skill | `ATTEMPT-TASK-BM-HANDOFF-001-I003-A001`，PASSED | `SO-FEATURE-DESC-0E1A457FD3F8-BUSINESS_MODEL-I003`，`BM-SKILL-CONTENT-R01` | `EVD-000021` |
| DEC | `ATTEMPT-TASK-BM-DEC-HANDOFF-001-I002-A001`，PASSED | `SO-FEATURE-DESC-C3507DA12485-BUSINESS_MODEL-I002`，`BM-DEC-CONTENT-R01` | `EVD-000019` |

两次 publish 成功，官方 `wk begin` 均返回 `REVIEW_REQUIRED / REVIEW_PENDING`，需要隔离上下文。缺少模型引用尚未阻断 publish；不能把发布成功写成 finalize 门禁通过。

官方 `wk context --trace-id` 查询显示两个唯一 Trace 的 `business_model_refs` 仍为空。原生业务模型通过门禁要求每个适用 Trace 有该引用（`runtime/_long_task/validation/task_reviews.py::_validate_passed_traceability`）。`requirement_doc.py` 的同步缺口及公共写入接口缺失已在原方案中复现；本次不通过 `NOT_APPLICABLE`、移除协作标志或伪造 Review 绕过。

## 已授权执行的两处数组登记

DocRoot 分别为仓库 `.p0/native-skill-content-approval` 和 `.p0/native-dec-content-approval`，版本均为 `V_P0_HANDOFF`。以下路径在各自 DocRoot 下解析。

| 来源 | 唯一 Trace | 修复前官方查询返回的 Trace 文档 SHA-256 | 模型文档 SHA-256 / 当前 Evidence |
| --- | --- | --- | --- |
| Skill | `TR-REQ-SKILL-CONTENT-001-001` | `3c2db62f0ec518dfd4f19778ce3c9885120df5b115fe55b2c2591b21bc41fa16` | `3f5d443e4f3e5ac81149a5e3f4c72894ea5f3dfd42bea73bdf16be25ba0d63f5` / `EVD-000020`，revision `BM-SKILL-CONTENT-R01` |
| DEC | `TR-REQ-DEC-CONTENT-001-001` | `86060c7a3638468395426cb311248fe240008baa3457d8938d3cc524afcdafb2` | `b89f01e59a9ec0e4ac094c6c89b1906c8bce80bb5a7a13f00e9cc554682dd3a0` / `EVD-000018`，revision `BM-DEC-CONTENT-R01` |

仅将各自指定 Trace 的一个数组从空数组改为：

```text
business_model_refs:
  version/V_P0_HANDOFF/module/COMMON_DEVELOP_DEC_INTEGRATION/business-model.md#content-approval-model
```

合计两处数组变更。`design_refs` 保持为空；后续 Design 审批与引用登记不包括在本次申请内。此前的影响引用保留。状态、需求摘要、验收项、Review、Attempt、StageOutcome、事件与其他字段均不在变更范围内。

当前模型 Evidence 中的 `design_ref` 只是满足模型阶段 Reviewer 输入策略的类型别名，不是 Design 阶段产物或批准。登记 `business_model_refs` 也仅建立已存在文档的事实关联，不表示模型审核通过。

## 执行护栏与回执

执行前暂停两个指定 Task 的全部写者。先用官方有限选择器复核两个唯一 Trace、完整文档摘要、空数组和当前模型 Evidence；任一内容或摘要变化即停止，不自行接受新摘要。

每个 Task 分别取得原生 `document_core.persistence.task_writer_lock` 的同一排他锁，锁内再次复核完整 Trace 摘要、唯一目标、空数组、模型文件摘要及显式 `content-approval-model` 锚点。拒绝 symlink。复制原内容后只设置该数组；将该数组恢复为空后，完整解析对象必须与原对象相等。先保存修复前原字节，再原子替换，并核对写入结果。锁内再次确认模型未变。

回执须包含 Task、Trace、前后摘要、模型摘要、备份位置与唯一变更范围，保存到 `.p0/approval-preparation/{skill,dec}-business-model-repair-receipt.md`。拒绝已执行回执的重放；两个 Task 独立记录，第二项失败时如实保留第一项结果，不无条件重跑。写者无法暂停、锁失败、摘要漂移或额外字段变化均停止。

执行脚本为 `.p0/approval-preparation/apply_approved_business_model_refs.py`，已通过静态语法编译，并在本次授权后执行。该脚本固定上述目标、摘要、文档和字段，并要求显式调用参数；参数本身不构成授权，只能在用户批准本方案后调用。

脚本在读取原生事实前明确拒绝 Python 优化模式，避免 `-O` 或 `PYTHONOPTIMIZE` 移除断言检查。

本次不修改技能安装代码、固定 checkout、冻结来源或已批准的需求分析正文。完成引用登记后，仍需当前业务模型的适用独立 Review、原生 validate、finalize/advance，以及后续完整 Design 审批和真实双源验证。

## 需要本次明确授权的原因

[common-develop-opt SKILL.md](/Users/shazhoulin/.codex/skills/common-develop-opt/SKILL.md) 明确要求：

> “Agent 不得直接打开或扫描任何项目运行时或 Skill 契约 `.json`/`.jsonl` 文件……包括修复、失败诊断和审计场景。……必须调用声明的查询脚本并使用其有界结果。”

公开查询可以确认缺口，现有公共写入接口不能补入这些模型引用。原用户授权只涉及两个 Task 的影响引用共四处数组，不包括本次两处 `business_model_refs`。因此本方案请求针对上述确切目标、文件和摘要的独立例外授权，不扩展到未知路径、未来 Design 或任意运行态修复。

## 独立方案审查与执行状态

隔离维护 Reviewer 已完成只读审计，结论通过，无开放 P0/P1：两个实际模型的内容摘要、唯一显式锚点、当前 ACTIVE SNAPSHOT Evidence 与有界 Trace 回执均匹配；公共同步缺口、原生通过门禁要求与具体脚本护栏已核对。审查提出的 Python 优化模式拒绝护栏已补入并静态复核，源码编译通过。

该独立方案审查不是原生业务模型 Review 或模型批准。随后用户明确选择“允许本次两处模型引用登记”，主会话已在暂停全部 Task 写者后执行这两处数组变更。

## 本次执行与复核结果

两份本地修复回执位于 `.p0/approval-preparation/skill-business-model-repair-receipt.md`、`dec-business-model-repair-receipt.md`，含原字节备份与前后摘要。修复后 Trace 摘要分别为 `be47f199229c2ec6f091585bf196eed2a6bdb3c60b8a6b1e7c2320cc72022ec1`、`b37adf495a77300f5885d1e71f3b86e6126853ddb6fb74a1bee45d38fdedff58`。只有指定 `business_model_refs` 数组改变，其他解析字段相等；未写状态、Review、Attempt、Outcome 或事件。

官方有限 Trace 查询确认两项引用正确，`design_refs` 仍为空；原生 `long_task.py validate` 两份均为 `PASSED / PARTIAL`，currentPhase=`business_model`，0 errors、0 warnings、0 open issues。派生回执保存在 `.p0/approval-preparation/{skill,dec}-bm-trace-repaired.log` 与 `{skill,dec}-bm-repaired-validate.log`。这些结果证明登记和结构校验成功，不证明模型阶段独立审核通过。随后已完成下列四类正式独立 Review。


## 模型阶段正式闭合

两份 Task 各自取得四类当前 revision 的隔离审核：TestDesignAgent `REV-000007`、BusinessModelReviewAgent `REV-000008`、ImpactAnalysisReviewAgent `REV-000009`、CrossModuleIntegrationReviewAgent `REV-000010`，全部 VERIFIED / PASSED，无 Issue。审核限定于来源审批治理模型，不批准完整技术来源。

PM 随后使用官方 `long_task.py finalize-phase`、`advance-phase` 串行推进：

| Task | 当前模型 revision | finalized Outcome | finalized 事件 | 后续阶段 |
| --- | --- | --- | --- | --- |
| Skill `FEATURE-DESC-0E1A457FD3F8` | `BM-SKILL-CONTENT-R01` | `SO-FEATURE-DESC-0E1A457FD3F8-BUSINESS_MODEL-I003` | `TE-000059` | design |
| DEC `FEATURE-DESC-C3507DA12485` | `BM-DEC-CONTENT-R01` | `SO-FEATURE-DESC-C3507DA12485-BUSINESS_MODEL-I002` | `TE-000052` | design |

官方有限事件查询回执为 `.p0/approval-preparation/{skill,dec}-bm-finalized-events.log`；推进后校验回执为 `{skill,dec}-bm-finalized-validate.log`。两份 validate 均为 PASSED / PARTIAL、currentPhase=design、0 errors、0 warnings、0 open issues。

已发现 Skill 冻结来源只有 13 行索引，须处理[完整来源纠正与原生重开](P0-SKILL-FULL-SOURCE-CORRECTION-20261111.md)后才能取得完整 Design 审批。本次模型引用授权已全部履行，不自动授权来源边界变更。P0 真实双源运行仍未开始。
