# Skill A+B 独立重建：业务建模

本阶段继续 `FEATURE-DESC-5755DD0F4FD2`，通过正式 `advance-phase` 从需求分析进入 `business_model`。输入绑定已 finalized 的需求分析 `sha256:a9e8a0057c7d9d0e9dad3f99be6e177dd498df638b854f2de6c1daae82579478`（TE-000025）。没有改变需求范围或上游批准。

## 本阶段产物

新 DocRoot 为 `.p0/native-skill-ab-rebuild-20261117`，版本为 `V_SKILL_AB_REBUILD_20261117`。

| 产物 | 相对本版本路径 | 含义 |
|---|---|---|
| 业务模型正文 | `module/COMMON_DEVELOP_DEC_INTEGRATION/rebuild-business-model.md` | 统一语言、权威边界、对象/聚合、不变量、状态/错误、恢复与验收交接 |
| 结构化模型 | `module/COMMON_DEVELOP_DEC_INTEGRATION/rebuild-business-model.yaml` | 依 Provider business-model Schema 编写的同一模型，不是新 Provider DTO 或 CLI 参数 |
| 流程增量 | `module/_flows/SKILL_AB_REBUILD/changes/FLOW-CHG-SKILL-AB-REBUILD-MODEL-001.yaml` | 在既有分析增量上追加当前模型锚点；技术设计引用仍未产生 |
| 流程预览 | `module/_flows/SKILL_AB_REBUILD/generated/` | 使用 Provider replay/renderer 生成的新模型映射预览，状态保持 PROPOSED |

模型包含 8 个术语、8 个场景、3 个实体、3 个值对象、2 个聚合、12 条不变量、3 组状态机及 8 类错误。状态语言只描述集成层的派生观察，不替代原生生命周期或 Binding 规范。模型以已有四条 Trace 和八条 AC 为边界，不开发生产订单系统。

## 追踪及保存边界

当前静态计划仅修改业务模型任务的真实输入 revision、精确输出文件和三项验证命令；其他九个阶段的静态任务未变。四条 Trace 只增加真实 `business_model_refs` 与说明，产品覆盖状态仍 PENDING，未填造后续设计、Case、实现和验证通过。

需求与分析正文、原影响/跨模块边界、分析 changeset、模块基线继续保持原字节。当前模型阶段合法更新派生流程预览和当前追踪/计划；此前确认/分析的 immutable Evidence、Review、事件和两份交付 ZIP 均保留。407 个旧任务文件未变。

## 来源与实际校验

初版发布 revision 为 `sha256:b73942682510c84929c8fac3e940f381fa245763d37cc5dfb97daf705e5c5c38`。

- EVD-000026：当前模型、真实映射/契约、需求、计划、流程及现有代码基础的来源 Bundle。
- EVD-000027、EVD-000028：模型 Markdown 与 YAML 的不可变 SNAPSHOT。
- EVD-000029：模型 Schema、稳定 ID/引用、状态可达性/终态及真实 Trace 锚点校验。
- EVD-000030：实际业务流程与模块/需求链接校验。
- EVD-000031：原生 Task 校验。

三项校验实际退出码均为 0。模型 Schema 校验使用 Provider 原 Schema，额外结构检查与工程行为测试分开。已有三脚本只读捕获用于可行性判断，保存原路径及复制前后/副本摘要；没有本阶段代码修改或工程测试通过声明。首次 Bundle 请求因同源重复被拒绝，随后按每源唯一项登记，原拒绝回执保留。

## 独立审核与阶段状态

初版通过结构检查后，独立审核发现三项 P1：

1. 验证观察身份依赖最终报告摘要，报告无条件必填，无法表示未启动、运行中、无报告失败和中断。
2. 工作包 readiness 只列 BLOCKED/READY，却没有与五值状态机及后继 generation 的明确对应。
3. 统一输入快照把未来 YAML、批准、工程/Binding 设为各阶段必需，又把设计/编码的获准输出变化误当输入漂移。

BusinessModelReviewAgent 正式提交 `REV-000006 / NEEDS_CHANGES`、`EVD-000032`，生成 `ISSUE-MR-0001`、`ISSUE-MR-0002`，本角色八条 Assertion FAILED。原生 Markdown 按汇总题映射准则：独立精确语义为 18 通过、4 需返修；原生汇总记录为 17 通过、5 否定，其中 RC-BM-001 是汇总题连带否定，没有独立术语语义缺陷。限制和真实逐项结论均保存在审核报告/Issue 中，没有私改政策或 Review Store。

正式 `reopen-phase --from-phase business_model` 已建立 I002，保留 I001 失败审核、Evidence、原生事件及原始来源，并将后续未执行阶段标记失效。此返修没有跨回需求或分析范围，也没有伪造用户上游边界确认。

R02 为 `sha256:ed77cea7d311e70bb355f2c02c1938b636698705776fa5d41319a39d17f1fdcf`，处理如下：

- 运行观察先分配稳定本地 ID，实际报告/摘要和退出码按状态可缺；PASSED 才强制真实成功结果、新报告和当前严格映射。服务输入是命令、目标及报告前态，新报告是输出。
- 工作包保存完整 state；readiness 只是当前可执行性的二值投影。被替代包必须定位不同后继，旧终态不可复活。
- 按原生动作选择必需、允许待创建、不适用和缺失输入；不存在目标没有伪造摘要。不可变上游输入与获准输出分别核验；测试时设计/源码/Binding 仍须不变。

R02 来源 Bundle 为 EVD-000033，模型快照为 EVD-000034/35，实际 Schema/流程/原生检查为 EVD-000036/37/38，均成功。独立复审确认验证报告身份和阶段输入/输出已经修复，但 T03 仍将旧 BLOCKED 包转成 READY 并“生成新 generation”，与新增的固定身份和旧包不复活规则冲突。`REV-000007 / NEEDS_CHANGES`、EVD-000039 记录这一残余，旧 Issue 0001/0002 正式 reopened，新建 ISSUE-MR-0003；没有将“驳回修复”误记为驳回真实 Issue。精确语义为 21 通过、1 需返修，公开汇总题生成 20 通过、2 否定，RC-BM-003 仅为聚合连带，报告如实说明。

正式当前阶段再次 reopen 到 I003 后，仅修改模型 Markdown/YAML：移除 T03，保留其他稳定转换 ID；旧 BLOCKED 包只可 SUPERSEDED 并定位不同后继，新包从 UNEVALUATED 独立评估，消除跨 generation 修改旧身份的路径。

当前 R03 revision 为 `sha256:05c6378806895a82eb57d44e01f6e383371c43b405019cb377c49fe6b176c2e5`，来源 Bundle 为 EVD-000040，模型快照为 EVD-000041/42，真实结构/流程/原生校验为 EVD-000043/44/45，全部成功。三条 Issue 已按当前真实来源登记 remediation，并由 BusinessModelReviewAgent 独立验证后 CLOSED；Owner 没有自证闭环。

R03 四类独立复审均已通过：

| Reviewer | Review | 准则 | 当前断言 | Evidence |
|---|---|---:|---:|---|
| BusinessModelReviewAgent | REV-000008 / PASSED | 22 / 22 | 8 / 8 VERIFIED | EVD-000046 |
| TestDesignAgent | REV-000009 / PASSED | 5 / 5 | 8 / 8 VERIFIED | EVD-000047 |
| ImpactAnalysisReviewAgent | REV-000010 / PASSED | 7 / 7 | 8 / 8 VERIFIED | EVD-000048 |
| CrossModuleIntegrationReviewAgent | REV-000011 / PASSED | 9 / 9 | 8 / 8 VERIFIED | EVD-000048（规范化去重） |

总计 **32 / 32** 条当前业务模型审核断言 VERIFIED，`openIssueCount=0`。各审核均复核 R03 完整输入，没有只审删除 diff。

原生 `long_task.py finalize-phase` 已成功产生 StageOutcome `SO-FEATURE-DESC-5755DD0F4FD2-BUSINESS_MODEL-I003`，最终事件为 `TE-000090 / STAGE_OUTCOME_FINALIZED`，时间 `2026-11-29T09:45:54+08:00`，状态 `PASSED`。定稿后 Task 校验 `PASSED`，0 warnings、0 errors、0 open issues；Evidence 校验 `PASSED`，共 48 条登记记录。`wk.py next` 返回 `ADVANCE_READY`，下一动作是进入 `design`，本轮未推进该阶段。

定稿前后 17 项 R03 Owner 输入摘要、407 个历史任务文件和前两份阶段交付包均无变化。当前业务模型快照已归档至 `.p0/skill-ab-business-model-delivery-20261120/skill-ab-business-model-20261120.zip`，清单及 ZIP/CRC 校验结果位于同目录 `MODEL-MANIFEST.json`、`delivery-check.json`。这是新独立任务的业务模型快照，不是 R06 恢复，也不会自动授权下一个阶段。

实际命令、源摘要、Owner attempt、快照、验证和审核回执位于 `.p0/skill-ab-business-model-audit-20261120/`。本轮模型不构成技术 Design 批准、实际实现、真实双源成功或 Release；项目 P0 仍为 BLOCKED。
