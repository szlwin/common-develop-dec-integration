#!/usr/bin/env python3
"""Prepare derived Agent work packages; never create lifecycle approvals."""
import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

try:
    from integration_router import (RouterError, _resolve, _resolve_path, _require_file,
                                    _output_dir, _content_digest, _record_command,
                                    _verify_design_approval)
except ImportError:
    from scripts.integration_router import (RouterError, _resolve, _resolve_path, _require_file,
                                            _output_dir, _content_digest, _record_command,
                                            _verify_design_approval)

STAGES = ('requirements', 'design', 'implementation', 'testing', 'binding')
KINDS = ('config', 'enum', 'data', 'view', 'rule', 'api', 'systems', 'business')
ROLES = dict(zip(STAGES, ('RequirementConfirmationAgent', 'DesignAgent', 'DevelopAgent', 'TestAgent', 'CompletionVerificationAgent')))
PROVIDERS = dict(zip(STAGES, ('common-develop-opt', 'dec-design', 'dec-implementation', 'dec-implementation', 'dec-implementation')))


def phase_contract(packet, *, ready):
    """Populate the shared phase/action contract without granting authority.

    Inputs are immutable snapshots captured during this preparation.  The
    write paths are merely the caller's declared scope and are exposed as
    authorized outputs only for a READY package; a BLOCKED package has no
    executable output boundary.
    """
    immutable = [
        {'path': str(item['path']), 'sha256': str(item['sha256'])}
        for item in packet.get('inputs', [])
    ]
    outputs = list(packet.get('writePaths', [])) if ready else []
    verification = [str(item.get('name')) for item in packet.get('verification', [])]
    packet['phaseAction'] = {
        'stage': packet['stage'],
        'provider': packet.get('provider'),
        'agent': packet.get('agent'),
        'nativePhase': (packet.get('nativeContext') or {}).get('phase'),
        'nativeRole': (packet.get('nativeContext') or {}).get('requiredAgent'),
    }
    packet['immutableInputs'] = immutable
    packet['authorizedOutputs'] = outputs
    packet['verificationCommands'] = verification
    seed = {
        'stage': packet['stage'],
        'provider': packet.get('provider'),
        'inputs': immutable,
        'writePaths': list(packet.get('writePaths', [])),
        'actions': [str(item.get('name')) for item in packet.get('actions', [])],
        'verification': verification,
        'nativeContext': packet.get('nativeContext'),
        'ready': bool(ready),
    }
    packet['generation'] = 'gen-' + _content_digest_bytes(json.dumps(seed, sort_keys=True).encode('utf-8'))[:16]


def _content_digest_bytes(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


def command(name, argv, cwd, **extra):
    return {'name': name, 'argv': [str(x) for x in argv], 'cwd': str(cwd), **extra}


def observe(packet, name, argv, cwd, parse=False):
    record = _record_command(name, [str(x) for x in argv], cwd, parse_json=parse)
    value = record.pop('_parsed_json', None)
    packet['commands'].append(record)
    if record['returncode']:
        raise RouterError(name + ' failed; fix the Provider input before continuing')
    if parse and not isinstance(value, dict):
        raise RouterError(name + ' did not return a JSON object')
    return value


def source(packet, path, purpose):
    packet['inputs'].append({'path': str(path), 'purpose': purpose, 'sha256': _content_digest(path)})


def read_resources(root, paths):
    return [str(_require_file(root, item, 'Provider resource')) for item in paths]


def in_scope(path, scopes):
    return any(path == scope or scope in path.parents for scope in scopes)


def native_context(args, packet, opt, task):
    try:
        from native_gate import native_commands
    except ImportError:
        from scripts.native_gate import native_commands
    native_commands(opt, task)  # Check the workflow Provider identity before querying it.
    cli = _require_file(opt, 'scripts/wk.py', 'common-develop-opt')
    context = observe(packet, 'native-next', [sys.executable, cli, 'next', '-g', 'ProjectManagerAgent',
                                           '--task-dir', task, '--json'], opt, parse=True)
    packet['nativeContext'] = context
    if context.get('status') != 'READY' or context.get('blockingReasons') or context.get('requiresUserDecision'):
        raise RouterError('native task is not ready; consume nativeContext blockers/required inputs')
    phases = {'requirements': ('requirement_confirmation', 'requirement_analysis'),
              'design': ('design',), 'implementation': ('development',),
              'testing': ('testing',), 'binding': ('code_review', 'completion_verification')}[args.stage]
    if context.get('phase') not in phases:
        raise RouterError('requested work does not match the native phase; follow nativeContext first')
    role = context.get('requiredAgent')
    if not isinstance(role, str) or not role.strip():
        raise RouterError('native next action has no responsible Agent')
    if args.stage in ('design', 'implementation', 'testing') and role != ROLES[args.stage]:
        raise RouterError('native next action belongs to another Agent/subgate; consume nativeContext first')
    packet['agent'] = role
    packet['work'].append('先消费 nativeContext.actionPlan、实际 Owner、Review 隔离要求和停止条件；只读查询不会推进阶段。')


def build(args, packet, output):
    project = _resolve(Path(args.project_root), 'project root', directory=True)
    opt = _resolve(Path(args.opt_root), 'common-develop-opt root', directory=True)
    task = _resolve(Path(args.task_dir), 'native task', directory=True)
    scopes = [Path(p).expanduser().resolve() for p in args.write_path]
    if not scopes:
        raise RouterError('provide explicit --write-path values from the authorized project scope')
    for path in scopes:
        if not in_scope(path, [project]):
            raise RouterError('write-path escapes project: ' + str(path))
        for provider in (opt, Path(args.dec_root).expanduser().resolve() if args.dec_root else opt):
            if in_scope(path, [provider]) or in_scope(provider, [path]):
                raise RouterError('write-path overlaps Provider installation: ' + str(path))
    packet['writePaths'] = [str(p) for p in scopes]
    packet['agent'] = ROLES[args.stage]
    packet['provider'] = PROVIDERS[args.stage]
    packet['resources'] = read_resources(opt, ['SKILL.md'])
    requirement = _resolve(Path(args.requirement), 'requirement document')
    canonical_requirement = task.parent.parent / 'requirement' / task.name / 'requirement.md'
    if requirement != canonical_requirement.resolve():
        raise RouterError('handoff requires this native task canonical requirement.md')
    source(packet, requirement, 'business scope, decisions and acceptance semantics')
    native_context(args, packet, opt, task)
    if args.stage == 'requirements':
        if not in_scope(requirement, scopes):
            raise RouterError('requirement document is outside explicit write-paths')
        packet['work'] += [
            '若当前动作为 Owner 编写，补齐目标、范围、角色、异常、禁止副作用和可观察验收；若为 Reviewer，只审查和提交原生 Review，不改写 Owner 文档。缺失业务决策交用户确认，不猜测。',
            '将确认后的业务事实交给原生需求分析/独立 Review；正式发布、finalize 和推进仍由原生 CLI 完成。']
        packet['expectedOutputs'] = ['当前 revision 的 Requirement Artifact、验收与流程/影响事实、未决决策和原生 Review 交接']
        packet['next'] = {'stage': 'design', 'when': '原生需求审核通过并实际进入 design，使用当前 Requirement revision',
                          'requires': ['--dec-root', '--design (可尚不存在)', '--kind (本次 kinds)', '设计目标在 --write-path 内']}
        return

    dec = _resolve(Path(args.dec_root), 'DEC checkout', directory=True)
    design_skill = dec / 'skills/dec-design'
    impl_skill = dec / 'skills/dec-implementation'
    design = Path(args.design).expanduser().resolve()
    if args.stage == 'design':
        # Native phase/validation/trace are the authority for confirmed requirements.
        validator = _require_file(opt, 'scripts/long_task.py', 'common-develop-opt')
        result = observe(packet, 'native-validate', [sys.executable, validator, 'validate', '-g', 'ProjectManagerAgent',
                                                  '--task-dir', task, '--json'], opt, parse=True)
        if result.get('status') != 'PASSED':
            raise RouterError('native requirement/design task validation failed')
        try:
            from native_gate import require_p0_current_requirement_trace
        except ImportError:
            from scripts.native_gate import require_p0_current_requirement_trace
        packet['requirementTraceSha256'] = require_p0_current_requirement_trace(task)
        if not in_scope(design, scopes):
            raise RouterError('design output is outside explicit write-paths')
        if not args.kind:
            raise RouterError('design authoring requires at least one --kind')
        packet['resources'] += read_resources(design_skill, ['SKILL.md', 'references/source-basis.md',
            'references/input-and-source-boundaries.md', 'references/dec-yaml-spec.md', 'references/yaml-spec/common.md'])
        for script in ('yaml_io.py', 'validate_dec_yaml.py'):
            _require_file(design_skill, 'scripts/' + script, 'dec-design')
        for kind in args.kind:
            fragment = 'system-information' if kind == 'systems' else kind
            packet['resources'] += read_resources(design_skill, ['references/yaml-spec/' + fragment + '.md'])
            template = _require_file(design_skill, 'templates/' + kind + '.yaml', 'DEC template')
            packet['actions'].append(command('read-template-' + kind,
                [sys.executable, design_skill / 'scripts/yaml_io.py', 'read', template], project))
        if len(args.kind) > 1:
            packet['resources'] += read_resources(design_skill, ['references/yaml-spec/cross-file.md', 'references/validation-rules.md'])
        if design.exists():
            _resolve_path(Path(args.design), 'canonical design')
            source(packet, design, 'existing canonical design revision')
            packet['actions'].append(command('read-design', [sys.executable, design_skill / 'scripts/yaml_io.py', 'read', design], project))
        packet['work'] += ['按已确认 Requirement 建模本次 kinds 和直接依赖，保留稳定 Design ID、YAML 路径与验收对应关系。',
            '使用模板和正式 yaml_io.py write/merge 写入明确的目标 YAML；JSON payload 必须来自需求事实。',
            '静态校验后将确切 YAML 摘要与 DEC Scope SNAPSHOT 提交原生独立 Design Review；校验成功不等于批准。']
        packet['actions'].append(command('write-canonical-yaml',
            [sys.executable, design_skill / 'scripts/yaml_io.py', 'write'], project,
            needsArguments=['目标 YAML 文件（须在 design/writePaths 内）', '--from-json JSON payload 文件或 -'], executable=False))
        packet['verification'].append(command('validate-design', [sys.executable, design_skill / 'scripts/validate_dec_yaml.py', design], project))
        packet['expectedOutputs'] = ['canonical YAML、稳定 Design ID/节点路径、AC → Design ID 交接',
                                     'DESIGN_GAP（如有）、原生独立 Design Review 输入与获批定位记录']
        packet['next'] = {'stage': 'implementation', 'when': '同一 YAML revision 获真实 finalized Design 批准；重新运行交接入口验证',
                          'requires': ['--design-approval', '--binding (可尚不存在)', '--design-id', '代码/Binding/test 的明确 --write-path']}
        return

    design = _resolve_path(Path(args.design), 'approved canonical YAML')
    approval = _resolve(Path(args.design_approval), 'native approval locator')
    packet['approval'] = _verify_design_approval(approval, design, opt, task, packet, 'handoff')
    source(packet, design, 'approved canonical design')
    source(packet, approval, 'native approval locator')
    packet['resources'] += read_resources(impl_skill, ['SKILL.md', 'references/dec-design-consumer-contract.md',
        'references/input-contract.md', 'references/implementation-workflow.md', 'references/implementation-binding.md'])
    for script in ('yaml_io.py', 'validate_binding.py'):
        _require_file(impl_skill, 'scripts/' + script, 'dec-implementation')
    # Validate actual design semantics before preparing code/test work.
    observe(packet, 'validate-design', [sys.executable, design_skill / 'scripts/validate_dec_yaml.py', design], project)
    ids = observe(packet, 'design-ids', [sys.executable, design_skill / 'scripts/yaml_io.py', 'read', design], project, parse=True)
    def collect_ids(value):
        if isinstance(value, dict):
            return ({value['id']} if isinstance(value.get('id'), str) else set()).union(
                *(collect_ids(v) for v in value.values()))
        if isinstance(value, list):
            return set().union(*(collect_ids(v) for v in value))
        return set()
    known = collect_ids(ids)
    if not args.design_id or not set(args.design_id).issubset(known):
        raise RouterError('provide --design-id values present in the current canonical YAML')
    packet['designIds'] = args.design_id
    binding = Path(args.binding).expanduser().resolve()
    if args.stage == 'implementation' and not in_scope(binding, scopes):
        raise RouterError('Binding output is outside explicit write-paths')
    if args.stage != 'implementation' or binding.exists():
        _resolve(binding, 'implementation Binding')
        source(packet, binding, 'current implementation mapping')
    packet['actions'].append(command('read-design', [sys.executable, impl_skill / 'scripts/yaml_io.py', 'read', design], project))
    if binding.exists():
        packet['actions'].append(command('read-binding', [sys.executable, impl_skill / 'scripts/yaml_io.py', 'read', binding], project))
    base = [sys.executable, impl_skill / 'scripts/validate_binding.py', '--design', design,
            '--binding', binding, '--project-root', project]
    if args.stage == 'implementation':
        packet['work'] += ['按所选 Design ID 检查真实调用链、Runtime capability、符号、Adapter/注册表与测试 seam；选择复用/扩展/修改/新建。',
            '编码前通过 yaml_io.py write/merge 建立 PLANNED Binding，列明策略、实现符号和测试 seam。',
            '仅在 writePaths 内实现代码和测试；不在应用层复制 Runtime 规则，缺口返回 DESIGN_GAP。',
            '实现完成后更新真实 symbol/test 映射；没有当前行为测试证据，不将节点批量标为 VERIFIED。']
        packet['actions'].append(command('write-binding', [sys.executable, impl_skill / 'scripts/yaml_io.py', 'write', binding, '--from-json', '-'], project,
                                         stdin='Agent 根据真实发现结果提供 Binding JSON payload；更新时使用 merge'))
        packet['verification'].append(command('check-implemented-symbols', base + ['--require-tests', '--require-symbols'], project))
        packet['expectedOutputs'] = ['实际工程代码与测试、PLANNED/IMPLEMENTED/VERIFIED 如实区分的 Binding、Design ID → code/test 对应关系与 DESIGN_GAP']
        packet['next'] = {'stage': 'testing', 'when': '范围内代码与测试已实现，Binding 符号核对通过',
                          'requires': ['现存 --binding', '显式 --test-arg 命令（在 project-root 执行）', '必要 --report-dir / --input']}
    elif args.stage == 'testing':
        if not in_scope(binding, scopes):
            raise RouterError('testing Binding updates require an explicit write-path')
        if not args.test_arg:
            raise RouterError('testing handoff requires an explicit real --test-arg command; no guessed build command')
        evidence = Path(args.evidence).expanduser().resolve() if args.evidence else project / 'target/dec-binding-evidence.json'
        if evidence in (project / 'target', project / 'build') or not in_scope(evidence, [project / 'target', project / 'build']):
            raise RouterError('test evidence must be under project target/ or build/')
        wrapper = _require_file(impl_skill, 'scripts/run_binding_verification.py', 'DEC test wrapper')
        observe(packet, 'preflight-test-binding', base + ['--require-complete', '--require-tests', '--require-symbols'], project)
        test_cmd = [sys.executable, wrapper, '--design', design, '--binding', binding, '--project-root', project, '--output', evidence]
        for report_dir in args.report_dir:
            if not in_scope((project / report_dir).resolve(), [project]):
                raise RouterError('test report directory escapes project')
            test_cmd += ['--report-dir', report_dir]
        for dep in args.input:
            dependency = _resolve_path(project / dep, 'test dependency')
            if Path(dep).is_absolute() or not in_scope(dependency, [project]):
                raise RouterError('test dependency must be relative and inside project')
            source(packet, dependency, 'additional test dependency')
            test_cmd += ['--input', dep]
        test_cmd += ['--'] + args.test_arg
        packet['work'] += ['按验收/Design ID 设计正常、失败、回滚、并发和兼容场景；按项目需要补齐断言与数据，保留测试独立性。',
            '核对真实测试环境和依赖版本，运行下面的测试包装命令；失败、跳过、无新报告或输入变化时停止，不复用旧证据。',
            '包装器不会自动把 Binding 标为 VERIFIED；只在相应行为实际通过后更新状态，并在最终 Binding 上重新运行包装器生成证据。不得在测试进程运行中改写输入。']
        packet['actions'].append(command('run-real-tests-with-evidence', test_cmd, project, executesTests=True))
        packet['verification'].append(command('check-fresh-test-evidence', base + ['--require-tests', '--require-symbols', '--require-evidence', '--evidence', evidence], project))
        packet['expectedOutputs'] = ['真实测试结果、新生成 JUnit 报告和 ' + str(evidence), '按所选 Design ID 归档结果，列明失败/跳过与未覆盖项']
        packet['next'] = {'stage': 'binding', 'when': '测试通过、证据摘要与当前设计/源码/Binding 一致',
                          'requires': ['现存 --evidence', '最终 Binding 状态与独立符合性 Review']}
    else:
        evidence = _resolve(Path(args.evidence), 'fresh test evidence')
        source(packet, evidence, 'fresh test run evidence')
        packet['resources'] += read_resources(impl_skill, ['references/conformance-review.md'])
        packet['work'] += ['核对范围内 Design ID 的真实实现、Runtime 承载、测试覆盖与当前 Evidence，不能以 ID 覆盖率代替行为已实现。',
            '独立 Reviewer 按 conformance-review.md 检查当前 revision；开发者自检不能代签独立 Review。',
            '所有验证通过后将确切输入/产物摘要和结论交原生流程；完成、归档与发布仍由其各自门禁决定。']
        strict = base + ['--require-complete', '--require-tests', '--require-symbols', '--require-evidence', '--require-ready', '--evidence', evidence, '--json']
        observe(packet, 'preflight-binding-ready', strict, project)
        packet['verification'].append(command('check-binding-ready', strict, project))
        packet['expectedOutputs'] = ['当前 Binding/符号/测试证据核验与独立符合性 Review 交接；失败项保留 BLOCKED/PLANNED', '供原生完成验证消费的源 revision 和 Evidence 引用']
        packet['next'] = {'stage': 'native-completion', 'when': 'Binding、真实测试和独立 Review 全部通过',
                          'requires': ['由 common-develop-opt 返回的当前完成验证动作；不得由交接包自动 finalize']}
    after = _verify_design_approval(approval, design, opt, task, packet, 'handoff-recheck')
    if after != packet['approval']:
        raise RouterError('approval/source changed while preparing handoff; regenerate the package')


def save(packet, output):
    target = output / 'development-handoff.json'
    temporary = target.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, target)
    lines = ['# Agent 开发交接', '', '状态：' + packet['status'], '阶段：' + packet['stage'],
             'Provider：' + str(packet.get('provider')), 'Agent：' + str(packet.get('agent')), '',
             '这是当前输入生成的派生工作包，不是批准、StageOutcome 或阶段完成证明。', '', '## 输入与允许修改范围', '']
    lines += ['- generation：' + str(packet.get('generation')), '- phaseAction：' + json.dumps(packet.get('phaseAction', {}), ensure_ascii=False),
              '- immutableInputs：' + str(len(packet.get('immutableInputs', []))),
              '- authorizedOutputs：' + ', '.join(packet.get('authorizedOutputs', []))]
    lines += ['- ' + item['path'] + ' (`sha256:' + item['sha256'] + '`)' for item in packet['inputs']]
    lines += ['- 可修改：' + path for path in packet.get('writePaths', [])]
    if packet.get('nativeContext'):
        lines += ['', '## 原生当前动作（必须先消费）', '', '```json',
                  json.dumps(packet['nativeContext'], ensure_ascii=False, indent=2), '```']
    if packet['status'] == 'BLOCKED':
        lines += ['', '## 阻塞原因', ''] + ['- ' + x for x in packet['blockers']]
    else:
        lines += ['', '## 按需读取', ''] + ['- ' + x for x in packet['resources']]
        lines += ['', '## 当前工作', ''] + [str(i+1) + '. ' + x for i, x in enumerate(packet['work'])]
        for section, key in [('执行动作', 'actions'), ('完成后验证', 'verification')]:
            lines += ['', '## ' + section, '']
            for item in packet[key]:
                lines += ['- ' + item['name'] + '（cwd: ' + item['cwd'] + '）', '', '```sh', shlex.join(item['argv']), '```', '']
                if item.get('needsArguments'): lines += ['待补实际参数：' + '；'.join(item['needsArguments'])]
                if item.get('stdin'): lines += ['stdin：' + item['stdin']]
        lines += ['', '## 交付与下一阶段', ''] + ['- ' + x for x in packet['expectedOutputs']]
        lines += ['', json.dumps(packet['next'], ensure_ascii=False)]
    lines += ['', '## 停止条件', ''] + ['- ' + x for x in packet['stopConditions']]
    (output / 'development-handoff.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Prepare actionable Agent handoffs; never execute code edits/tests or advance lifecycle')
    parser.add_argument('--stage', choices=STAGES, required=True)
    for name in ('opt-root', 'task-dir', 'project-root', 'requirement', 'output'):
        parser.add_argument('--' + name, required=True)
    for name in ('dec-root', 'design', 'design-approval', 'binding', 'evidence'):
        parser.add_argument('--' + name)
    parser.add_argument('--write-path', action='append', default=[])
    parser.add_argument('--design-id', action='append', default=[])
    parser.add_argument('--kind', action='append', choices=KINDS, default=[])
    parser.add_argument('--test-arg', action='append', default=[], help='one real test argv element; use --test-arg=-q for flags')
    parser.add_argument('--report-dir', action='append', default=[])
    parser.add_argument('--input', action='append', default=[], help='test dependency relative to project root')
    args = parser.parse_args(argv)
    packet = {'schema': 'common-develop-dec/development-handoff/v1', 'stage': args.stage, 'status': 'BLOCKED',
              'authority': 'DERIVED_AGENT_WORK_PACKAGE', 'commands': [], 'inputs': [], 'resources': [], 'work': [],
              'actions': [], 'verification': [], 'blockers': [], 'phaseAction': {'stage': args.stage},
              'immutableInputs': [], 'authorizedOutputs': [], 'verificationCommands': [],
              'generation': 'gen-' + _content_digest_bytes(args.stage.encode('utf-8'))[:16],
              'stopConditions': [
                  '缺失业务决定、必需输入、原生动作阻断或 Provider 校验失败时停止。',
                  '源 revision、批准、代码/Binding 或允许范围变化后重新生成交接包；不得重用旧包推进。',
                  '任何写入必须在本次授权 writePaths 内；额外构建/测试输出遵循明确项目命令和环境。',
                  'YAML/XML 仅用 Provider 正式脚本访问；DESIGN_GAP 返回设计阶段，不在实现中改写设计。']}
    try:
        roots = [Path(p).expanduser().resolve() for p in (args.opt_root, args.dec_root, args.project_root, args.task_dir, args.design) if p and Path(p).is_dir()]
        proposed_output = Path(args.output).expanduser().resolve()
        for value in (args.requirement, args.design, args.design_approval, args.binding, args.evidence):
            if value and in_scope(Path(value).expanduser().resolve(), [proposed_output]):
                raise RouterError('output directory must not contain an input or planned source: ' + value)
        output = _output_dir(Path(args.output), roots)
        try:
            required = [] if args.stage == 'requirements' else ['dec_root', 'design']
            if args.stage in ('implementation', 'testing', 'binding'): required += ['design_approval', 'binding']
            if args.stage == 'binding': required += ['evidence']
            missing = [key for key in required if not getattr(args, key)]
            if missing: raise RouterError('missing handoff inputs: ' + ', '.join(missing))
            build(args, packet, output)
            for item in packet['inputs']:
                if _content_digest(Path(item['path'])) != item['sha256']:
                    raise RouterError('input changed while preparing handoff: ' + item['path'])
            packet['status'] = 'READY'
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            packet['status'] = 'BLOCKED'
            packet['actions'] = []
            packet['verification'] = []
            packet['blockers'].append(str(exc))
        phase_contract(packet, ready=packet['status'] == 'READY')
        save(packet, output)
        print(json.dumps({'status': packet['status'], 'stage': args.stage, 'handoff': str(output / 'development-handoff.md')}, ensure_ascii=False))
        return 0 if packet['status'] == 'READY' else 1
    except (ValueError, OSError) as exc:
        print(json.dumps({'status': 'BLOCKED', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
