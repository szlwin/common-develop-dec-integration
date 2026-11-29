# 自编排 P0 执行计划

## 目的

在不依赖 `common-develop-opt` native lifecycle 的前提下，验证本项目能否稳定消费固定版本的 DEC provider，并把 native workflow 缺陷与 DEC 验证结果分开记录。

自编排结果只能证明本仓库的可复现集成链通过；它不生成 common-develop-opt 的 StageOutcome、Review、Artifact 或审批，也不把 fixture Gate 当作 native approval。

## 固定输入

- integration 项目：当前仓库
- DEC checkout：`.p0-pinned-doc-eq-code-Dgremlin-skills-v2`
- DEC commit：`4fb21242498746365c201fdf2a7fd8052f3a122a`
- common-develop-opt checkout：`.p0-pinned-common-develop-opt-v2`
- common-develop-opt commit：`b26715f6779b373b4f840b519ba9725fed5d789a`

## 阶段

### A. 基线与来源锁定

检查工作区、固定 checkout 的 Git HEAD、DEC YAML tree digest，并确认输出目录位于 DEC checkout 之外。

### B. DEC Design 校验

依次执行 canonical YAML validator、确定性 XML converter check 和 HTML regeneration；任何失败都阻断后续阶段。

### C. DEC Java provider 校验

安装 Runtime，执行 YAML inspect、Java generate，并对隔离生成项目运行 Maven tests。

### D. DEC implementation provider 校验

执行静态 binding 校验，再运行 DEC 自带的真实测试证据 wrapper；保存命令日志、日志 SHA-256 和 typed artifact lineage。

### E. Release readiness 分层检查

单独运行 `--require-ready`。Demo 当前存在 `PLANNED` Design ID，因此预期失败；该失败只表示产品尚未 ready，不否定前四阶段的 provider 验证。

### F. Native 边界检查

对固定 common-develop-opt 执行 native negative check，确认空任务不能伪造 Design/PASSED。对已有 native bootstrap 结果记录 `task_plan.json` 初始化阻断，不修改 native ledger。

### G. 结论与复现

运行 `check_p0_evidence.py`，生成自编排报告，结论采用以下枚举：

- `SELF_ORCHESTRATED_DEC_VERIFIED`：B 至 E 的完整 DEC 链通过，且 native negative check 通过。
- `SELF_ORCHESTRATED_BLOCKED`：任一必要 provider 或证据检查失败。
- `NATIVE_P0_APPROVAL_BLOCKED`：始终保留，直到真实 native task、独立 Review、Design/PASSED StageOutcome 和内容绑定 Revision 全部存在。

## 当前执行预期

已有 `.p0/dec-full-fixture-output` 满足完整 DEC provider 链，状态为 `VERIFIED_WITH_FIXTURE`；本计划会把它重新解释为自编排 DEC 验证，不提升其 native 可信度。`productReleaseReady` 保持 `false`，整体 P0 仍为 `BLOCKED`。

## 后续升级条件

只有在拿到真实、独立审查的 native Design 证据后，才切换到 `check_dual_source_binding.py` 和 `p0_integration.py --dual-binding`。自编排计划不会自行补写 `task_plan.json`、`task_events.jsonl` 或 StageOutcome。
