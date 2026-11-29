# FF4 新需求草稿与任务计划登记 — 2026-11-16

## 授权与边界

用户已授权为 `FEATURE-DESC-FF4D36244366` 创建新的 Requirement Artifact 与
task plan，因为原始输入包不可恢复。现有 Intake 只提供
`NEW_REQUIREMENT / STANDARD_FEATURE_FLOW`，没有业务标题、模块、验收标准或
变更范围。

## 本次登记

- 创建新的 canonical `requirement.md` 草稿，明确标记为待用户确认；
- 创建首个 `requirement_confirmation` 任务，Owner 为
  `RequirementConfirmationAgent`，Reviewer 为 `RequirementAnalysisAgent`；
- 保留原有 FF4 事件、Intake、Evidence 和空 Traceability，不覆盖历史；
- 不创建通过状态、Revision、StageOutcome 或验收断言。

## 停止条件

需求标题、主模块、功能范围、Acceptance 语义和影响项确认前，不能发布
PASSED Requirement Artifact，也不能推进到 `requirement_analysis`。
