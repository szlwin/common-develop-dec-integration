# Skill 完整设计来源纠正候选 — 2026-11-11

## 已确认的问题

当前补充任务 `FEATURE-DESC-0E1A457FD3F8` 冻结的 `sources/skill-design.md` 是原版本模块 R06 文件的原字节副本，但只有 13 行：topic、revision、结构化来源指针及一句摘要。此前将其称为“完整 R06 正文”不准确。仅审核该文件不能证明完整 Skill 技术设计已审，不能据此创建可消费的 Design/PASSED。

本轮 BusinessModelReview、TestDesign、Impact 和 CrossModule 独立审核针对来源审批的治理模型，不构成完整技术来源的 Design 审批。原已完成任务 `FEATURE-DESC-2BBDB1275425` 的历史与已批准 DEC 来源身份不因此被改写。

## 已准备的完整来源候选

官方 `evidence.py show --evidence-id EVD-000061` 返回原任务 finalized R06 Design 所绑定的 BUNDLE，其完整技术设计成员为：

| 字段 | 官方绑定及本地核对事实 |
| --- | --- |
| 原任务 finalized Design | `TE-000250` / `SO-FEATURE-DESC-2BBDB1275425-DESIGN-I006` |
| 原生批准 revision | `DESIGN-SKILL-AB-R06@bm-p0-dual-source` |
| Evidence | `EVD-000061`，design_ref / BUNDLE，整体摘要 `2234412635bcd11b753992bf4e466f199d08a812301b279d5f2d0fcd60cfdf98` |
| 完整设计成员原路径 | `version/V_P0/module/COMMON_DEVELOP_DEC_INTEGRATION/generated/COMMON_DEVELOP_DEC_INTEGRATION_design_preview.yaml` |
| BUNDLE 内成员 | `files/0001-b2d1aae93c9af9a7.yaml` |
| 原字节长度 | 48,499 bytes |
| 成员 SHA-256 | `c695addb275726ad4488aa9c1bacd2fdf6de3608c9b06066199453a2cf55d057` |
| 已准备原字节副本 | `.p0/approval-preparation/skill-source-correction-candidate/skill-design-full.md` |

当前成员文件与官方 BUNDLE metadata 的大小及 SHA 完全匹配。候选副本保留原字节，包括内部 `R05` 标题；原生 R06 审批身份与文件内部标题分别记录，不能通过重标标题来伪造一致性。先前仅依据 `R05` 标题排除该文件不充分：该具体字节成员实际被原任务 R06 Outcome 引用。

该完整成员包含 16 个必需章节、9 个矩阵及 39 行、7 段叙述、5 个实现策略决策。只读执行 `design_doc.py validate --stage ready` 返回 valid=true、0 errors、0 warnings、0 未解决占位符，10 项 readiness gates 均已勾选。此检查仅证明结构就绪，不替代新 Task 的独立 Design 审核，也不自动批准其技术结论。

原生 Evidence 查询回执保存在上述候选目录 `original-r06-bundle-evidence.log`。当前 13 行冻结来源与候选完整来源都保留，尚未替换任何已确认输入。

## 建议的确切纠正范围

在 Skill 补充任务内新增完整来源 `version/V_P0_HANDOFF/requirement/FEATURE-DESC-0E1A457FD3F8/sources/skill-design-full.md`，内容固定为上述 48,499 字节，SHA 固定为 `c695addb275726ad4488aa9c1bacd2fdf6de3608c9b06066199453a2cf55d057`；原 13 行 `sources/skill-design.md` 保留作旧输入历史。

因确认需求明确冻结了旧文件与摘要，不能直接用新文件覆盖该事实。建议经用户确认后，以官方 `wk confirm` 登记此边界决策，再从 `requirement_confirmation` 正式 reopen Skill 补充任务：

1. 同一份 canonical `requirement.md` 更正来源路径、摘要、完整性说明和已确认决策；不新增 A+B 业务行为。
2. 重新完成需求确认、需求分析和业务模型的当前 revision、Evidence 与独立 Review，保留旧迭代历史。依赖旧来源身份的 Skill 阶段结论由原生机制失效或取代，不能搬用旧 Review 证明新输入。
3. 在 Design 阶段审查完整来源原字节及实际实现事实，建立 `sha256:c695addb275726ad4488aa9c1bacd2fdf6de3608c9b06066199453a2cf55d057` output revision 与真实 Scope SNAPSHOT；所有适用独立 Reviewer 实审通过后才能 finalize。
4. DEC Task `FEATURE-DESC-C3507DA12485` 及其十文件来源摘要不变，继续自身阶段；原已完成 Task 的事件、状态、Review、归档与 checkpoint 不变。

本次候选不授权改写任何 canonical JSON/JSONL，不扩大已执行的影响/模型引用修复范围；未来若再遇没有公共接口的引用写入，仍需列明具体变更后处理。不会以 fixture、SHA 标签或结构校验替代批准。

## 当前执行状态

完整候选、来源回执与结构就绪检查均已准备。尚未登记边界确认、reopen、修改需求或替换冻结来源。隔离只读方案核对已通过，完整审查记录见 `.p0/approval-preparation/skill-source-correction-candidate/audit.md`，范围内无开放 P0/P1。审查独立复核了官方 Outcome→BUNDLE→完整成员的引用链、候选原字节、旧源身份及重开边界。官方 `wk confirm --preview` 返回 written=false、alreadyConfirmed=false；未登记授权或执行重开。两份业务模型已正式 finalized（Skill TE-000059、DEC TE-000052），并推进 Design。用户已于 2026-11-11 明确同意来源纠正和原生重开。PM 已登记 `AUTHORIZATION_BATCH_CONFIRMED` `TE-000061`（requestFingerprint `ca52c0dd…f0152`），并消费该确认执行 Skill `requirement_confirmation` Iteration 003 重开。完整来源已写入 `sources/skill-design-full.md`，原 13 行索引保留；需求确认 revision `REQCONF-SKILL-CONTENT-R03` 已发布，待 RequirementAnalysisAgent 独立审核。


## 为何需要来源边界决定

[common-develop-opt 的 SKILL.md](/Users/shazhoulin/.codex/skills/common-develop-opt/SKILL.md)规定“不猜测需求、范围、验收语义、Owner、停止条件或不可逆取舍”，并将“确认范围”列为用户职责。此规则本身不要求每次修复都再次确认；本次需要决定，是因为当前已确认需求第 4.4 节明确固定了旧 SHA `2ba419…1139`，并写明“预览文件仍标注 R05，不能作为 R06 正文替代；本次审核以冻结副本为准”。完整 BUNDLE 成员的出处核对推翻了该排除理由，更换为新 SHA 会更改明确冻结的审批输入。此前两处模型引用授权未包含这项变更。

拟执行新增完整原字节来源、保留旧索引、从 Skill 的 requirement_confirmation 正式重开并重做相关上游审核。DEC 与原完成任务保持既有身份；本决定不批准技术设计内容，不豁免任何阶段或 Review。
