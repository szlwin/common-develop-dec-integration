# 开发阶段交接

`scripts/development_handoff.py` 把原生任务与 DEC Provider 输入组合为 Agent 可执行的工作指引。它只查询原生状态、读取输入及运行静态校验；实际设计、编码和测试由消费工作包的 Agent 执行。Provider 的业务规范、审批规则和 Binding 结构仍以上游为准。

## 消费工作包

1. 确认用户的目标、原生任务、项目根目录及允许修改路径。`--write-path` 是既有授权的声明，参数本身不创造授权。输出目录必须在项目、Provider、task 和设计目录外，防止污染来源。
2. 为当前工作类型生成交接。读取 `development-handoff.json` 和便于阅读的 `.md`。仅在 `status=READY` 时消费 `resources`、`work`、`actions`；检查输入摘要和原生 `nativeContext`。包内命令为 argv/cwd，按其工作目录执行，不把用户输入拼接成 shell 命令。
3. 按原生实际角色处理 `nativeContext.actionPlan`、会话隔离和子门禁，再在授权范围内完成工作。`actions` 中 `executable=false` 的命令模板需要先补齐实际文件/JSON payload；不得原样执行。JSON stdin 必须由真实需求或工程发现结果产生。编码需直接检查项目符号、调用链和测试，不能只生成交接说明。
4. 完成后执行 `verification` 并检查退出码和实际报告。失败则修正本阶段产物；业务/设计缺口返回上游，来源变化后重新生成工作包。只有原生 CLI 的真实批准才能推进生命周期；交接包没有 finalize 权限。
5. 提交当前 revision 的产物和证据，按原生下一动作继续。若下一阶段是 `test_design`、`implementation_plan`、TDD 子门禁或 `code_review`，先遵循原生流程；本入口会拒绝提前开始其他阶段。不得将下表的 Provider 工作顺序当作跳阶段许可。

`READY` 表示可以开始工作，不是完成、Review PASSED 或发布许可。`commands` 是本次准备中已执行的只读查询/校验；`actions` 和 `verification` 是待执行步骤。`BLOCKED` 会清除可执行步骤并覆盖同目录旧包，保留原因与原生上下文。源输入、批准或工程变化后必须重新生成，旧包不能充当授权凭证。

每个 JSON 工作包还包含统一的阶段契约：`phaseAction`（阶段、Provider、Agent
和原生 phase/role）、`immutableInputs`（本次读取的绝对路径及 SHA-256）、
`authorizedOutputs`（仅 READY 包暴露的既有 `writePaths`）、
`verificationCommands`（待执行校验名称）和 `generation`（`gen-<16 hex>`）。
这些字段用于让消费 Agent 复核输入和失效，不会创造新的写权限或替代原生
finalize/advance。任何 BLOCKED 包都没有可执行输出范围；输入改变后必须生成新的
generation。

## 阶段与交付

| 工作类型 | 准入条件 | Agent 实际工作与交付 |
| --- | --- | --- |
| `requirements` | 原生当前为需求确认/需求分析且 READY；存在该 task 的 canonical requirement.md | Owner 补齐范围、角色、异常和可观察验收；Reviewer 仅审核，不改写 Owner 文档。业务决策缺失时询问用户。按原生完成 Requirement Artifact 与独立 Review。 |
| `design` | 原生当前为 DesignAgent 的 design 动作；任务校验及当前需求追踪通过 | 只读取所选 `--kind` 的模板、规范片段和直接依赖，用正式 yaml_io.py 建模，保留 Design ID、路径与 AC 对应关系。支持尚未存在的 YAML 文件/目录。静态校验后提交确切摘要与 Scope SNAPSHOT 给独立 Design Review。 |
| `implementation` | 原生当前为 DevelopAgent 的 development 动作；当前 YAML 获真实 finalized Design 批准；所选 IDs 存在 | 发现符号/Runtime 能力，建立 PLANNED Binding，按复用/扩展/修改/新建策略完成真实代码和测试。Binding 可以尚不存在。更新真实 symbol/test 映射并验证。遇到 DESIGN_GAP 返回设计，不改写获批 YAML。 |
| `testing` | 原生当前为 TestAgent 的 testing 动作；现存 Binding 的完整性、测试映射及符号校验通过；显式实际测试 argv | 按验收补齐行为测试，使用正式 run_binding_verification.py 执行工程命令，生成新 JUnit 和 Evidence。包装器在项目根目录运行测试，拒绝失败、陈旧报告及运行中输入变化。不会自动把 Binding 改成 VERIFIED。 |
| `binding` | 原生 code_review 或 completion_verification 动作；现存 Binding 和 Evidence；严格就绪校验通过 | 核对当前设计、符号、测试与真实行为，按上游 conformance-review.md 交独立 Reviewer，完成原生代码审核/完成验证的证据交接。开发者自检不能代签。 |

实现及后续三类交接在准备前后核对真实原生 Design 批准、Evidence、来源摘要及失效事件，不接受仅有 `status: PASSED` 的外部 JSON。[批准定位记录格式](integration-router-contract.md)与校验路由共用；它只是现有批准的定位器，不能用来创建批准。每个阶段都要求该 task 对应的 `version/<version>/requirement/<task>/requirement.md`。

## 调用示例

以下为同一项目的参数示意；先替换成实际绝对路径，并在原生允许当前阶段时逐项运行。`common-develop-opt` 根目录指包含 SKILL.md 和 scripts 的目录。不要一次执行所有示例。

```bash
OPT=/providers/common-develop-opt
DEC=/providers/doc-eq-code-Dgremlin-skills
PROJECT=/work/app
TASK=/work/app/docs/version/V1/task/TASK-001
REQ=/work/app/docs/version/V1/requirement/TASK-001/requirement.md
DESIGN=/work/app/design
BINDING=/work/app/implementation-binding.yaml
APPROVAL=/work/approvals/design-approval.json
OUT=/work/handoffs
shared=(--opt-root "$OPT" --task-dir "$TASK" --project-root "$PROJECT" --requirement "$REQ")

# 需求文档须已由原生任务初始化；未决业务输入不能猜测。
python3 scripts/development_handoff.py "${shared[@]}" \
  --stage requirements --write-path "$REQ" --output "$OUT/requirements"

# 新设计目标可以尚不存在；按需重复 --kind，避免加载全部规范。
python3 scripts/development_handoff.py "${shared[@]}" \
  --stage design --dec-root "$DEC" --design "$DESIGN" \
  --kind api --kind systems --write-path "$DESIGN" --output "$OUT/design"

# 当前 YAML 的原生独立 Design 审核，以及原生要求的计划/TDD 前置动作完成后：
approved=(--dec-root "$DEC" --design "$DESIGN" --design-approval "$APPROVAL" \
  --binding "$BINDING" --design-id API-001)
python3 scripts/development_handoff.py "${shared[@]}" "${approved[@]}" \
  --stage implementation --write-path "$PROJECT/src" --write-path "$PROJECT/tests" \
  --write-path "$BINDING" --output "$OUT/implementation"

# 原生代码审核等前置动作通过后，显式提供真实工程测试命令。
# 这里示意 Maven；使用项目实际命令及对应的新 JUnit 报告目录。
python3 scripts/development_handoff.py "${shared[@]}" "${approved[@]}" \
  --stage testing --write-path "$PROJECT/tests" --write-path "$BINDING" \
  --test-arg=./mvnw --test-arg=-q --test-arg=clean --test-arg=test \
  --report-dir target/surefire-reports --input pom.xml --output "$OUT/testing"

# 上一步工作包的实际测试已执行成功；最终 Binding 变化后重新运行包装器。
python3 scripts/development_handoff.py "${shared[@]}" "${approved[@]}" \
  --stage binding --evidence "$PROJECT/target/dec-binding-evidence.json" \
  --write-path "$PROJECT/reviews" --output "$OUT/binding"
```

可重复 `--design-id`；它们必须存在于当前 YAML 的正式读取结果中。测试命令每个 argv 元素用一个 `--test-arg`，带 `-` 的值使用等号形式；不推测构建命令。证据输出限项目 `target/` 或 `build/`，`--report-dir` 和附加 `--input` 限项目内部。测试产生的构建/报告文件遵循该显式项目命令；源代码、测试与 Binding 的修改必须在 `writePaths` 内。

更新 Binding 状态后应在最终 Binding 上重新运行包装器，避免旧证据摘要失效。`binding` 准备会实际运行严格 `validate_binding.py`（complete/tests/symbols/evidence/ready），但符合性独立 Review 与原生完成批准仍须实际执行。
