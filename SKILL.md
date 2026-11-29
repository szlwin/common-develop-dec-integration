---
name: common-develop-dec-integration
description: 当用户要求开发业务需求（requirements、design、implementation、testing、binding 五阶段交接）、生成或消费 Agent 工作包（scripts/development_handoff.py）、运行 common-develop-opt、dec-design 与 dec-implementation 的只读路由校验（scripts/integration_router.py），或执行 common-develop 与 DEC 的 P0 集成验收时使用；不代行 common-develop-opt 原生 Review、不替代 DEC 规范、不做通用 Provider 注册。
---

# common-develop-dec-integration

这是独立的跨仓库集成 Skill。它组合三个可独立运行的 Provider：通用研发流程由 **common-develop-opt** 提供，DEC canonical YAML 由 **dec-design** 提供，代码实现与 Binding 由 **dec-implementation** 提供。集成层只负责阶段路由、输入边界、证据关联和 fail-closed，不复制 Provider 的生命周期、Review 或 DEC 业务语义；开发和测试本集成本身不要求先运行任何 Provider 的生命周期。

## 先选择工作入口

- **开发业务需求**：阅读 [开发阶段交接](docs/development-handoff.md)，使用 `scripts/development_handoff.py` 生成当前阶段的 Agent 工作包，再实际执行允许范围内的建模、编码、测试和验证。先读取工作包指定的上游资料和 `nativeContext.actionPlan`；原生当前阶段、负责角色和 Review 隔离要求优先，不能跳过原生计划、TDD、代码审核等动作。
- **只校验已有产物**：使用下节的 `scripts/integration_router.py`。
- **运行历史 P0 集成验收**：使用下文 P0 专用规则及 [双来源 Design 绑定契约](docs/dual-source-design-binding.md)、[Gate 合约](docs/gate-contract.md)、[native 正向操作说明](docs/native-positive-runbook.md)。

开发入口支持 `requirements → design → implementation → testing → binding` 五类工作交接；这是 Provider 工作映射，不是替代原生生命周期的五步流程。工作包只报告 `READY/BLOCKED`，不代表阶段完成。缺少输入、原生前置条件、真实 Design 批准或校验失败时停止对应工作，报告具体缺口；来源变化后重新生成工作包。`READY` 后必须由 Agent 完成实际工作并检查验证命令结果，不能把准备工作包当作实现成功。YAML/XML 通过上游正式脚本读写；实现中发现语义缺口返回 `DESIGN_GAP`，走原生重新设计/审核。

## 独立三 Provider 路由

固定路由入口是 `scripts/integration_router.py`，不要求把本集成 Skill 安装到任一 Provider 内：

路由 CLI 的稳定参数是 `--stage`、`--output`、`--opt-root`、`--task-dir`、`--dec-root`、`--design`、`--design-approval`、`--binding`、`--project-root`、`--render-html` 和 `--require-complete`；以脚本 `--help` 为最终参数来源。

| 阶段 | Provider | 必要输入 | 主要结果 |
| --- | --- | --- | --- |
| `workflow` | `common-develop-opt` | Skill 根目录、原生 task 目录 | 只读 task 校验和事件查询；不伪造生命周期批准 |
| `design` | `dec-design` | DEC checkout、canonical YAML 文件或目录 | YAML 校验、XML 可转换检查，可选 HTML 派生 |
| `implementation` | `dec-implementation` | 已批准 YAML、Design Approval 定位记录、原生 Skill/task 目录、Binding、实现项目根目录 | Binding 前后查询真实 finalized Design、Evidence 与失效事件；可选要求 Design ID 全覆盖 |

每次路由都在输出目录写入 `integration-route.json`。Provider 缺失、输入 revision 不可解析、正式命令非零退出或输出目录位于 Provider 根目录内时，结果为 `BLOCKED`，不会写入批准结论。完整输入契约见 [integration-router-contract.md](docs/integration-router-contract.md)。

## P0 场景决策

| 用户场景 | 动作与边界 |
| --- | --- |
| 没有 native Gate，只想验证 DEC 链 | 使用 `--demo-fixture-gate`；明确说明这是 fixture，不能代表 common-develop-opt 原生通过。 |
| 有 Gate JSON，但没有 native task 目录 | 视为 **unverified**，要求补齐 `--native-opt-root` 与 `--native-task-dir`；不得据此声明 native 验收。 |
| Skill A+B 双源任务（当前主控） | 先用 `check_dual_source_binding.py` 预检，再用 `--dual-binding`、`--skill-task-dir`、`--skill-design-source` 加 DEC 原生参数运行；事后用 `check_dual_source_positive_evidence.py`。 |
| 历史 DEC-only 单源任务 | 仅当 native Design 实际审查的是 DEC YAML 时，使用 `--gate`、`--native-opt-root`、`--native-task-dir`；v1 不适用于 Skill A+B。事后检查器是 `check_native_positive_evidence.py`。 |
| YAML 变更导致 Gate 摘要不匹配 | 立即停止，交回上游重新确认、固定来源并 Review。 |
| 只要静态检查 | 使用 `--static-only`；结果只能是 `PARTIAL_STATIC_ONLY`，不能表示代码集成完成。 |
| 已有路由报告需要解读 | 先读取 `integration-route.json` 的 `status`、`blockers`、`commands` 和 `phaseAction`；逐条保留 blocker，不把 `PASSED`、fixture 或 `static-only` 升格为 native 或产品通过。 |

## P0 执行规则

0. 先运行 `python3 -m unittest discover -s tests`。环境、依赖或仓库状态异常时先处理该问题，不进入 Maven 或 Provider 阶段。
1. 从本集成仓库根目录运行命令（或将脚本和输入改为绝对路径）；先阅读 `README.md`、`docs/gate-contract.md`，确认 DEC checkout、Java 21、Python 3.9+、测试 MySQL 和输出目录。输出目录必须在 DEC checkout 外，不能把相对路径解析到 Provider 根目录。
   MySQL 只在实际运行 DEC 集成测试或测试包装器时是硬前提；单元测试、静态检查和 `--static-only` 不需要 MySQL。数据库不可用时保留真实的 `BLOCKED` 或 `PARTIAL_STATIC_ONLY`，不要把环境缺失改写为通过。
2. 固定 Provider 链是 `dec-design` → `dec-java-lite` → `dec-implementation`。正式 native 交接必须来自 common-develop-opt 的真实 `wk start/begin/progress`、独立 Review 和 `long_task.py finalize-phase`。适配器只读调用 `long_task.py validate` 与 `task-events`，核对最近一次 `STAGE_OUTCOME_FINALIZED` 事件中的 `design/PASSED` StageOutcome、Revision、producer、Evidence 和后续失效事件。
3. 当前双源路径使用以下组合：

   ```sh
   python3 scripts/check_dual_source_binding.py \
     --binding <DUAL_BINDING> \
     --opt-root <COMMON_DEVELOP_OPT> \
     --skill-task-dir <SKILL_TASK> \
     --dec-task-dir <DEC_TASK> \
     --skill-design-source <SKILL_DESIGN_SOURCE> \
     --dec-root <DEC_CHECKOUT>

   python3 scripts/p0_integration.py \
     --dec-root <DEC_CHECKOUT> --output <OUTSIDE_DEC_DIR> \
     --gate <DEC_GATE> --native-opt-root <COMMON_DEVELOP_OPT> \
     --native-task-dir <DEC_TASK> --dual-binding <DUAL_BINDING> \
     --skill-task-dir <SKILL_TASK> --skill-design-source <SKILL_DESIGN_SOURCE>

   python3 scripts/check_dual_source_positive_evidence.py --output <OUTSIDE_DEC_DIR>
   ```

   Skill A+B 的 CI 工作流 `.github/workflows/p0-native-positive.yml` 必须提供五个相对 integration 仓库根的输入：`gate_path`、`dual_binding_path`、`skill_task_dir`、`dec_task_dir`、`skill_design_source`。缺任何一个都不能回退到 legacy v1。
4. 只有历史 DEC-only 任务才使用单源命令；其正向结果必须由 `scripts/check_native_positive_evidence.py` 核实。没有真实获批任务时，fixture 或人工 JSON 只能用于负向/离线契约测试。
5. 消费 `p0-report.json`、`artifact-manifest.json` 和实际命令日志。任何错误、缺失、过期、fixture 或 `PARTIAL` 都不得改写为 `PASSED`。`--require-ready` 是 Runner 在 `release-readiness` 阶段内部执行的检查，不是 `p0_integration.py` 的参数。

## 禁止清单

- 不得把失败、阻断、缺证据或未验证改写为通过。
- 不得篡改 YAML/XML、原生 task/event、Gate 或 Evidence 来制造通过。业务开发阶段可在授权范围内通过 Provider 正式脚本编写 canonical YAML 和 Binding；P0 校验器保持输入只读。
- 集成脚本不得代行 common-develop-opt 的 Review、独立 Reviewer 签署或生命周期推进；Agent 只按原生实际角色与授权执行相应动作。
- 不得把 fixture 绿灯、静态检查或离线 checker 结果说成 native 验证。
- 不得把 `productReleaseReady` 与集成结论合并；产品发布是独立判定。
- 不支持动态 SPI、Provider 自动发现或通用 Provider 注册。

## 输出契约

开发交接：报告工作包 `READY/BLOCKED`、实际已完成的工作、验证结果和下一项原生动作；仅准备包时明确说明尚未执行设计/编码/测试。包中的 `verification` 是待执行命令，执行日志位于 `commands`，两者不能混称通过。只读路由校验报告 `integration-route.json` 的结果。

以下契约仅适用于 P0 验收运行。

最终汇报必须：

1. 原样引用 `p0-report.json` 中的 `integrationStatus` 和 `p0AcceptanceStatus` 两个枚举值，不加“基本”“等价于”等升格措辞。
2. 逐条列出 blocker（包括缺失输入、native 状态、Provider/测试失败和失效证据），并单独报告 `productReleaseReady`。
3. 固定声明：`fixture`、`static-only`、单独 checker 或本适配器成功，均不构成 common-develop-opt native 验收；双源 handoff 也不等于完整 Skill 生命周期或产品 READY。
