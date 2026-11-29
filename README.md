> **当前状态（2026-11-11）**：本地原生任务 `FEATURE-DESC-2BBDB1275425` 已 `COMPLETED`，正式 checkpoint 为 `d461c50a5bbe49af6b154add17f5fdbdb0a989fd`。**项目 P0 仍 BLOCKED**：当前 Skill Design 的 Revision 与 Scope Evidence 不符合双源入口契约，且未找到独立 DEC Design 批准、双源 Binding 或真实双源成功运行。两份独立补充 Task 的需求确认已完成；用户批准的四处追踪引用修复已执行，需求分析 R02 已通过四类独立审核、关闭 P1 并 finalized，模型引用已按本次授权登记；业务模型 R01 已通过四类独立审核并 finalized，两任务均推进 Design。Skill 原冻结来源实为 13 行索引；用户已授权来源纠正，完整 R06 Evidence 成员已写入并保留旧索引，Skill requirement_confirmation 已正式重开为 Iteration 003，REQCONF-SKILL-CONTENT-R03 已发布，待独立 RequirementAnalysis Review。见[完整来源纠正方案](docs/reviews/P0-SKILL-FULL-SOURCE-CORRECTION-20261111.md)。详见[已执行的影响引用修复](docs/reviews/P0-CONTENT-APPROVAL-TRACE-REPAIR-20261110.md)与[已执行的两处模型引用登记](docs/reviews/P0-CONTENT-BUSINESS-MODEL-TRACE-REPAIR-20261111.md)。历史审计记录中的60个适配器测试通过；历史 DEC fixture 证据通过检查。详见[本次验收对账](docs/reviews/P0-ACCEPTANCE-RECONCILIATION-20261110.md)和[当前验收矩阵](docs/P0-acceptance.md#current-acceptance-20261110)。
>
> **补充状态（2026-11-30）**：集成入口、开发交接和防腐化契约已完成本地验证，`python3 -m unittest discover -v -s tests` 为 **86/86 通过**；六类代表性 requirements/design/implementation/testing/binding/阻断场景的行为验证记录见 [SKILL 行为验证](docs/reviews/SKILL-BEHAVIOR-VERIFICATION-20261130.md)。P0 双源 native-positive 的独立批准与真实 Provider 运行仍按上文规则单独判定。

> **治理范围**：[P0 A+B 必做 / C 可选 / D 独立验收矩阵](docs/P0-skill-scope-governance-20261025.md) 继续适用。原生 Standard Task 的实际强制 Gate 不因此豁免。下文早期“完整软件 E2E 才算 Skill P0 完成”陈述保留作历史基线，已由当前范围决议取代；有关独立软件 E2E 见 [Issue #2](https://github.com/szlwin/common-develop-dec-integration/issues/2)。

# common-develop-dec-integration — P0

Integrates **common-develop-opt**, **dec-design**, and **dec-implementation** as three fixed, independently usable Providers. This repository is the independent integration Skill: it owns routing and evidence boundaries, but does not fork or replace any upstream lifecycle, DEC rule, Runtime, or Binding contract.

- `dec-design` validates canonical YAML, checks deterministic XML conversion and regenerates HTML.
- `dec-java-lite` builds Runtime, inspects YAML, generates Java to an isolated output directory, and tests the generated project.
- `dec-implementation` checks real Design ID bindings, runs the existing Demo test-evidence wrapper, validates evidence, and evaluates `--require-ready` separately.

## Agent development handoff

For actual development, start with [the development handoff guide](docs/development-handoff.md). `scripts/development_handoff.py` prepares stage-specific Agent instructions for requirements, DEC design, implementation, testing and Binding verification, including upstream resources, explicit write scope, command argv, verification and next-stage prerequisites. The Agent then performs the actual work. Native phase/role checks preserve required planning, TDD and independent Review steps; implementation requires a genuinely approved current YAML revision.

The generated `development-handoff.json` / `.md` report `READY` or `BLOCKED`. Preparation runs read-only native queries and Provider validations; it does not execute project tests, edit YAML/code or advance the lifecycle. Tests run when the Agent executes the generated official test-wrapper command. A ready work package is not evidence of completed implementation or native acceptance.

## Independent provider routing (existing artifacts)

The integration layer can be developed and tested without running `common-develop-opt` as its own development workflow. Use the fixed router when a task must cross the three Provider boundaries:

```bash
# Validate a native workflow handoff (read-only)
python3 scripts/integration_router.py \
  --stage workflow \
  --opt-root /absolute/path/to/common-develop-opt \
  --task-dir /absolute/path/to/native/task \
  --output /absolute/path/to/router-output

# Validate DEC design and optionally render HTML
python3 scripts/integration_router.py \
  --stage design \
  --dec-root /absolute/path/to/doc-eq-code-Dgremlin-skills \
  --design /absolute/path/to/canonical-yaml-or-directory \
  --render-html \
  --output /absolute/path/to/router-output

# Validate implementation Binding against approved DEC YAML
python3 scripts/integration_router.py \
  --stage implementation \
  --opt-root /absolute/path/to/common-develop-opt \
  --task-dir /absolute/path/to/native-dec-design-task \
  --dec-root /absolute/path/to/doc-eq-code-Dgremlin-skills \
  --design /absolute/path/to/approved-canonical-yaml \
  --design-approval /absolute/path/to/external-design-approval.json \
  --binding /absolute/path/to/implementation-binding.yaml \
  --project-root /absolute/path/to/implementation-project \
  --require-complete \
  --output /absolute/path/to/router-output
```

The router writes `integration-route.json`, records bounded command evidence, and fails closed on missing Provider inputs or non-zero Provider commands. See [the router contract](docs/integration-router-contract.md).

**Provenance:** The official `common-develop-opt` CLI validates the completed local Skill A+B task and its finalized Design outcome. That outcome is not yet consumable by the dual-source entrypoint: its Revision is a descriptive label and its Design Evidence is a BUNDLE rather than the required reviewed Scope SNAPSHOT. A separate approved DEC task and dual-source Binding were not found in the inspected local inputs. The adapter checks native CLI results, source digests and Artifact lineage before accepting a handoff. Fixture evidence remains DEC-side verification; native role authorization and Reviewer independence remain upstream responsibilities. See the [current audit](docs/reviews/P0-ACCEPTANCE-RECONCILIATION-20261110.md) for the exact evidence and remaining prerequisites.

## Local quick start

Requirements: Python >= 3.9, Java 21, Maven wrapper executability, and a checkout of [doc-eq-code-Dgremlin-skills](https://github.com/szlwin/doc-eq-code-Dgremlin-skills). Full tests require an available MySQL test database; see the DEC Demo docs. No edits to either upstream source repo are needed.

```bash
# Run adapter unit and negative tests (no remote dependencies)
python3 -m unittest discover -v -s tests

# Clone upstream outside this integration repository (when network is available)
git clone https://github.com/szlwin/doc-eq-code-Dgremlin-skills.git ../doc-eq-code-Dgremlin-skills

# A fixture-only local smoke run. Output MUST be outside the DEC checkout.
python3 scripts/p0_integration.py \
  --dec-root ../doc-eq-code-Dgremlin-skills \
  --output ../p0-evidence --demo-fixture-gate --static-only

# Full integration exercise against DEC real scripts, compiler, Maven and tests:
python3 scripts/p0_integration.py \
  --dec-root ../doc-eq-code-Dgremlin-skills \
  --output ../p0-full-evidence --demo-fixture-gate
```

For **externally approved workflow evidence**, replace `--demo-fixture-gate` with `--gate /path/to/design-gate.json`. The gate must come from a real `common-develop-opt` run and use the contract described in [`docs/gate-contract.md`](docs/gate-contract.md). The runner cannot attest the native workflow; it can only check the exported evidence's structure, separation of stated identities and snapshot integrity.

## Native common-develop-opt task handoff (P0 read-only bridge)

The actual Gitee source has been inspected at commit `b26715f6779b373b4f840b519ba9725fed5d789a`. The exact public commands are `scripts/long_task.py validate` and `scripts/long_task.py task-events`. The integration calls those read-only commands and requires the **latest** finalized `design/PASSED` StageOutcome to match the handoff revision and producer. The upstream validator—not a self-reported JSON reviewer string—checks the task ledger and independent Review rules.

```bash
python3 scripts/p0_integration.py \
  --dec-root ../doc-eq-code-Dgremlin-skills \
  --output ../p0-native-output \
  --gate /path/to/actual-design-handoff.json \
  --native-opt-root /path/to/common-develop/skills/common-develop-opt \
  --native-task-dir /path/to/project_doc/version/V_3.0/task/TARGET-ID
```

The external handoff JSON still freezes the canonical DEC YAML tree digest and must be bound to the native `output_revision`. It is *not* a substitute for a native StageOutcome. Unless both `--native-opt-root` and `--native-task-dir` are provided, external gate JSON remains **unverified** even if it claims `native-export`. A synthetic fixture cannot be combined with native validation.

CI now has a separate job that fetches the pinned Gitee Skill and **proves a native unapproved task fails closed**. This is not a positive, independently reviewed dual-Skill scenario; see [P0 acceptance ledger](docs/P0-acceptance.md). The P0 acceptance field remains blocked until such a run is recorded.

## Run outputs and quality semantics

`p0-report.json` records actual commands, exit codes and log SHA-256 hashes. `artifact-manifest.json` records typed output hashes, parent artifact digests and the upstream design Gate revision. `logs/` stores stdout/stderr, `design-html/` regenerated HTML, `generated-java/` new generator output. `demo/order-payment-app/target/dec-binding-evidence.json` is produced by DEC's own real test wrapper inside the **throwaway DEC checkout**, and must be archived separately by CI if required. Do not use the adapter to modify canonical YAML or generated XML directly.

| Result | Meaning |
| --- | --- |
| `BLOCKED` | A prerequisite, real DEC command, test or binding check failed. No downstream success can be inferred. |
| `PARTIAL_STATIC_ONLY` | Validator, XML check, HTML and static Binding passed. Generation and real tests were explicitly not run. |
| `VERIFIED_WITH_FIXTURE` | All three DEC providers ran successfully with a **synthetic gate**. **Does not verify common-develop-opt.** |
| `DEC_VERIFIED_EXTERNAL_GATE_CONSUMED` | All DEC checks ran and an external native-export-shaped gate was accepted. Still **does not independently verify** upstream lifecycle. |

`productReleaseReady` is separate. Current upstream Demo documentation states that **107/111 IDs are VERIFIED and 4 are PLANNED**. Consequently `--require-ready` should fail, and the adapter must preserve that fact even if the fixed-provider integration tests succeed. Unit tests alone never justify a product-ready claim.

## Scope and known limits

P0 provides a **fixed** adapter and an auditable, sequential dependency chain. It does **not** (1) replace the common-develop-opt workflow engine or its Review gates; (2) support dynamic provider selection, Standard/Lightweight/-min mode routing, or generic SPI (planned P1); (3) validate real external payment/SMS/MongoDB systems; (4) declare the Demo product release-ready. The provided GitHub Actions workflow uses a fixture gate and is therefore only DEC-side integration verification. Full native dual-Skill validation requires an actual, verifiable common-develop-opt export.

Sources: [DEC Demo](https://github.com/szlwin/doc-eq-code-Dgremlin-skills/blob/main/demo/README.md), [DEC integration results](https://github.com/szlwin/doc-eq-code-Dgremlin-skills/blob/main/demo/INTEGRATION.md), [dec-design](https://github.com/szlwin/doc-eq-code-Dgremlin-skills/blob/main/skills/dec-design/SKILL.md), [dec-implementation](https://github.com/szlwin/doc-eq-code-Dgremlin-skills/blob/main/skills/dec-implementation/SKILL.md).


### P0 native content-binding requirement

For positive native handoffs, the **native** design `output_revision` and the Gate `revision` must both equal `sha256:<DEC-YAML-tree-digest>` (digest algorithm in `docs/gate-contract.md`). This revision must be set through common-develop-opt's **real** approved artifact and independent Review process, *before* native `finalize-phase`; the adapter does not rewrite task events or create approvals. Any later native phase reopen/invalidation blocks reuse of the old design StageOutcome. Existing arbitrary-label gates remain valid for fixture-only DEC validation, but not native-positive handoff.


### Approved native handoff: reproducible positive test entrypoint

See [native-positive-runbook.md](docs/native-positive-runbook.md) for the approved design lifecycle, SHA-bound Revision convention, and the exact StageOutcome/Review evidence requirements. [p0-native-positive.yml](.github/workflows/p0-native-positive.yml) is an **explicitly triggered** CI job for a real, sanitized approved task + Gate stored in this repo. It runs the native opt CLI and DEC providers, then [check_native_positive_evidence.py](scripts/check_native_positive_evidence.py). Neither the task nor a successful independent Review is presently included. The CI remains unexecuted for a genuine positive task; the overall P0 Gate remains BLOCKED.


### Independent upstream regressions (P0 audit)

The complete standalone [upstream regression workflow](.github/workflows/p0-upstream-regression.yml) separately tests original Gitee common-develop-opt (Python 3.9) and pinned GitHub DEC design, implementation and Java Runtime. [Successful CI #39146485409](https://github.com/szlwin/common-develop-dec-integration/actions/runs/39146485409) records 360 native unit tests, 80 dec-design tests, 24 dec-implementation tests and the standalone Maven Reactor build. This closes the standalone regression gap, **not** the absent native-approved positive handoff. See [P0 acceptance ledger](docs/P0-acceptance.md).


### Exact order/payment review candidate (not an approval)

The [P0 native review candidate workflow](.github/workflows/p0-review-candidate.yml) checks and exports a stable digest of the pinned upstream DEC canonical YAML, including individual file hashes and an explicit `AWAITING_INDEPENDENT_NATIVE_REVIEW` status. [Successful candidate generation #39147972411](https://github.com/szlwin/common-develop-dec-integration/actions/runs/39147972411) is **not** a substitute for the independent original `common-develop-opt` Design Review. See [review scope](docs/P0-native-design-review.md) and [open P0 completion blocker #1](https://github.com/szlwin/common-develop-dec-integration/issues/1). Only an actual approved native StageOutcome and later phase proof can close P0.


### Historical requirement confirmation handoff (2026-10-19)

At this historical handoff, the authentic Gitee `common-develop-opt` RequirementConfirmationAgent had published a requirement Artifact and its six manual Review assertions were PENDING. The handoff required an isolated `RequirementAnalysisAgent` session. See the original [handoff guide](docs/P0-requirement-review-handoff.md); the current local task and its finalized outcomes are recorded in the [2026-11-10 audit](docs/reviews/P0-ACCEPTANCE-RECONCILIATION-20261110.md).


### Historical Skill A+B bootstrap: separate Design sources (2026-10-25)

The historical Skill A+B bootstrap target was FEATURE-DESC-2AD10B7DBDCA. Its R01 requirement Artifact was **Owner PASSED / PUBLISHED**, awaiting isolated Review. The [dual-source contract](docs/dual-source-design-binding.md) established independent native Design StageOutcomes and scope evidence for Skill and DEC. The v2 consumer was subsequently implemented; the current local target is `FEATURE-DESC-2BBDB1275425`. See the original [execution/handoff report](docs/reviews/P0-SKILL-AB-R01-FOUR-STEP-EXECUTION-20261025.md) and the [current acceptance audit](docs/reviews/P0-ACCEPTANCE-RECONCILIATION-20261110.md).


### 2026-10-25 R01 evidence recheck and dual-source Runner

A verified original R01 task package is now directly byte-checked (39/39), and its genuine native nextAction is isolated RequirementAnalysisAgent Review. The [evidence report](docs/reviews/P0-SKILL-AB-R01-EVIDENCE-RECHECK-20261025.md) distinguishes Owner Artifact PUBLISHED from native Reviewer PENDING. The [dual source v2 CLI](docs/dual-source-design-binding.md) is wired for separately reviewed Skill Design and DEC YAML Design inputs; no such pair of genuinely approved StageOutcomes has been supplied. CI fixtures never count as full P0 approval.


### Current v2 Skill A+B Native-positive CI (distinct from historical DEC-only handoff)

The manual-only [.github/workflows/p0-native-positive.yml](.github/workflows/p0-native-positive.yml) now requires a separate genuinely reviewed Skill Design native task and DEC YAML native task, an immutable dual-source binding, the actual reviewed Skill Design source and the DEC native Gate. Five input paths are mandatory and repository-relative (gate_path, dual_binding_path, skill_task_dir, dec_task_dir, skill_design_source); there is no implicit v1 or synthetic fixture fallback. The workflow runs the dual-source preflight, full fixed DEC Provider/Java/JUnit chain, and post-run [v2 evidence verifier](scripts/check_dual_source_positive_evidence.py). See [runbook](docs/native-positive-runbook.md) and [binding contract](docs/dual-source-design-binding.md).

No two genuinely independent authorized finalized Design outcomes are present in the public repo. CI readiness is not CI execution; P0 stays BLOCKED. Never upload private workflow tasks or credentials to public Actions.
