# Skill 行为验证记录（2026-11-30）

本记录把 `SKILL.md` 的六类工作交接规则映射到可执行的离线场景测试。测试使用仓库内 fixture，不声称任何上游 native approval、Provider 真实运行或产品发布就绪。

## 执行命令

```sh
python3 -m unittest -v \
  tests.test_development_handoff.DevelopmentHandoffTests.test_requirements_preserves_native_role_and_action_plan \
  tests.test_development_handoff.DevelopmentHandoffTests.test_design_prepares_new_yaml_and_selected_templates \
  tests.test_development_handoff.DevelopmentHandoffTests.test_implementation_prepares_binding_without_writing_it \
  tests.test_development_handoff.DevelopmentHandoffTests.test_testing_builds_wrapper_argv_without_running_tests \
  tests.test_development_handoff.DevelopmentHandoffTests.test_binding_preflights_strict_evidence_and_rechecks_approval \
  tests.test_integration_router.IntegrationRouterTests.test_rejects_invalid_native_handoffs_before_binding
```

结果：**6/6 通过**。

## 场景对照

| 场景 | 对应行为 | 测试证据 |
| --- | --- | --- |
| requirements | 保留原生 Agent 与 action plan，并把 READY 交接到 design | `test_requirements_preserves_native_role_and_action_plan` |
| design | 只准备模板读取和 canonical YAML 写入动作，不直接写文件 | `test_design_prepares_new_yaml_and_selected_templates` |
| implementation | 读取当前 Design ID 并准备 Binding 动作，不自动改写 Binding | `test_implementation_prepares_binding_without_writing_it` |
| testing | 生成显式测试 argv/cwd/report 输入，不在准备阶段执行测试 | `test_testing_builds_wrapper_argv_without_running_tests` |
| binding | 在 Binding 前后核对严格 Evidence、Design ID 和就绪参数 | `test_binding_preflights_strict_evidence_and_rechecks_approval` |
| 阻断 | native handoff 无效时在 Binding 前阻断，不继续执行后续 Provider | `test_rejects_invalid_native_handoffs_before_binding` |

这些场景只证明集成层按文档约定准备或阻断工作包；实际需求、设计、编码、测试、Review、finalize 和发布仍由原生 Provider 与用户授权决定。
