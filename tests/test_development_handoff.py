"""Offline work-package tests. These Provider fixtures are not native approvals."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from . import test_integration_router as router_tests
except ImportError:  # unittest discover imports test modules as top-level names.
    import test_integration_router as router_tests

write_script = router_tests.write_script

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / 'scripts/development_handoff.py'


class DevelopmentHandoffTests(unittest.TestCase):
    def fixture(self, root, stage='implementation'):
        _, _, _, events, task, approval = router_tests.IntegrationRouterTests().implementation_fixture(root)
        opt, dec, project = root / 'opt', root / 'dec', root / 'project'
        design_skill = dec / 'skills/dec-design'
        impl_skill = dec / 'skills/dec-implementation'
        for skill, resources in ((design_skill, ['source-basis', 'input-and-source-boundaries',
                'dec-yaml-spec', 'yaml-spec/common', 'yaml-spec/api', 'yaml-spec/system-information',
                'yaml-spec/cross-file', 'validation-rules']),
                (impl_skill, ['dec-design-consumer-contract', 'input-contract', 'implementation-workflow',
                             'implementation-binding', 'conformance-review'])):
            (skill / 'SKILL.md').parent.mkdir(parents=True, exist_ok=True)
            (skill / 'SKILL.md').write_text('fixture resource')
            for name in resources:
                file = skill / ('references/' + name + '.md')
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('fixture resource')
        for kind in ('api', 'systems'):
            path = design_skill / ('templates/' + kind + '.yaml')
            path.parent.mkdir(exist_ok=True)
            path.write_text('fixture template')
        for skill in (design_skill, impl_skill):
            write_script(skill / 'scripts/yaml_io.py', "import json\nprint(json.dumps({'nodes':[{'id':'API-01'}]}))\n")
        write_script(design_skill / 'scripts/validate_dec_yaml.py', 'raise SystemExit(0)\n')
        write_script(impl_skill / 'scripts/run_binding_verification.py',
                     "from pathlib import Path\nPath(" + repr(str(root / 'tests-executed')) + ").touch()\n")
        requirement = task.parent.parent / 'requirement' / task.name / 'requirement.md'
        phase, role = {'requirements': ('requirement_confirmation', 'RequirementConfirmationAgent'),
                       'design': ('design', 'DesignAgent'), 'implementation': ('development', 'DevelopAgent'),
                       'testing': ('testing', 'TestAgent'),
                       'binding': ('completion_verification', 'CompletionVerificationAgent')}[stage]
        context = root / 'next.json'
        context.write_text(json.dumps({'status': 'READY', 'phase': phase, 'requiredAgent': role,
            'blockingReasons': [], 'requiresUserDecision': False,
            'actionPlan': [{'action': 'execute_next', 'command': 'native-action-from-fixture'}]}))
        write_script(opt / 'scripts/wk.py',
                     'from pathlib import Path\nprint(Path(' + repr(str(context)) + ').read_text())\n')
        # Requirement authoring must be scoped inside project. Other stages only read it.
        if stage == 'requirements':
            moved = project / 'version'
            (root / 'version').rename(moved)
            task = moved / 'V_TEST/task/FEATURE-TEST'
            requirement = task.parent.parent / 'requirement' / task.name / 'requirement.md'
        binding = project / 'binding.yaml'
        if stage != 'implementation':
            binding.write_text('fixture Binding')
        evidence = project / 'target/evidence.json'
        evidence.parent.mkdir()
        evidence.write_text('{}')
        args = ['--stage', stage, '--opt-root', str(opt), '--task-dir', str(task),
                '--project-root', str(project), '--requirement', str(requirement),
                '--dec-root', str(dec), '--design', str(root / 'design.yaml'),
                '--design-approval', str(approval), '--binding', str(binding),
                '--design-id', 'API-01', '--evidence', str(evidence),
                '--write-path', str(requirement if stage == 'requirements' else project / 'src'),
                '--write-path', str(binding), '--output', str(root / 'output')]
        return args, context, events, task

    def run_handoff(self, args):
        result = subprocess.run([sys.executable, str(HANDOFF), *args], text=True, capture_output=True)
        output = Path(args[args.index('--output') + 1])
        packet = json.loads((output / 'development-handoff.json').read_text()) if output.exists() else None
        return result, packet

    def require_ready(self, args):
        result, packet = self.run_handoff(args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(packet['status'], 'READY')
        self.assertEqual(packet['authority'], 'DERIVED_AGENT_WORK_PACKAGE')
        return packet

    def require_blocked(self, args):
        result, packet = self.run_handoff(args)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(packet['status'], 'BLOCKED')
        self.assertEqual(packet['actions'], [])
        self.assertEqual(packet['verification'], [])
        self.assertTrue(packet['blockers'])
        return packet

    def test_requirements_preserves_native_role_and_action_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            args, context, *_ = self.fixture(Path(tmp), 'requirements')
            data = json.loads(context.read_text())
            data['requiredAgent'] = 'RequirementAnalysisAgent'
            context.write_text(json.dumps(data))
            packet = self.require_ready(args)
            self.assertEqual(packet['agent'], 'RequirementAnalysisAgent')
            self.assertEqual(packet['nativeContext']['actionPlan'], data['actionPlan'])
            self.assertEqual(packet['next']['stage'], 'design')

    def test_native_decisions_phases_and_subgates_block_authoring(self):
        for change in ({'requiresUserDecision': True}, {'status': 'BLOCKED'},
                       {'blockingReasons': ['missing flow']}, {'phase': 'implementation_plan'},
                       {'requiredAgent': 'TDDReviewAgent'}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                args, context, *_ = self.fixture(Path(tmp))
                data = json.loads(context.read_text()); data.update(change)
                context.write_text(json.dumps(data))
                packet = self.require_blocked(args)
                self.assertEqual(packet['nativeContext'], data)

    def test_design_prepares_new_yaml_and_selected_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root, 'design')
            new_design = root / 'project/design'
            args[args.index('--design') + 1] = str(new_design)
            args += ['--write-path', str(new_design), '--kind', 'api', '--kind', 'systems']
            packet = self.require_ready(args)
            self.assertFalse(new_design.exists())
            self.assertEqual([x['name'] for x in packet['actions']],
                             ['read-template-api', 'read-template-systems', 'write-canonical-yaml'])
            self.assertFalse(packet['actions'][-1]['executable'])
            self.assertTrue(any(x.endswith('system-information.md') for x in packet['resources']))
            self.assertEqual(packet['next']['stage'], 'implementation')

    def test_design_requires_current_requirement_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root, 'design')
            design = root / 'project/design'
            args[args.index('--design') + 1] = str(design)
            args += ['--write-path', str(design), '--kind', 'api']
            Path(args[args.index('--requirement') + 1]).write_text('changed requirement')
            self.require_blocked(args)

    def test_implementation_prepares_binding_without_writing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root)
            packet = self.require_ready(args)
            self.assertEqual(packet['designIds'], ['API-01'])
            self.assertEqual(packet['next']['stage'], 'testing')
            self.assertTrue(any(a['name'] == 'write-binding' for a in packet['actions']))
            self.assertFalse((root / 'project/binding.yaml').exists())
            self.assertFalse((root / 'binding-called').exists())
            self.assertEqual([x['name'] for x in packet['commands']].count('design-ids'), 1)

    def test_ready_packet_exposes_phase_contract_and_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root)
            packet = self.require_ready(args)
            self.assertEqual(packet['phaseAction']['stage'], 'implementation')
            self.assertEqual(packet['phaseAction']['agent'], 'DevelopAgent')
            self.assertEqual(packet['phaseAction']['provider'], 'dec-implementation')
            self.assertTrue(packet['immutableInputs'])
            self.assertEqual(packet['authorizedOutputs'], packet['writePaths'])
            self.assertEqual(packet['verificationCommands'],
                             [item['name'] for item in packet['verification']])
            self.assertRegex(packet['generation'], r'^gen-[0-9a-f]{16}$')
            first_generation = packet['generation']
            Path(args[args.index('--requirement') + 1]).write_text('changed')
            blocked = self.require_blocked(args)
            self.assertNotEqual(blocked['generation'], first_generation)
            self.assertEqual(blocked['authorizedOutputs'], [])

    def test_approval_and_design_failures_clear_actions(self):
        for case in ('unapproved', 'unknown-id', 'changed-requirement', 'invalid-yaml', 'missing-resource', 'wrong-provider'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args, _, events, _ = self.fixture(root)
                if case == 'unapproved': events.write_text('{"events":[]}')
                elif case == 'unknown-id': args[args.index('--design-id') + 1] = 'UNKNOWN'
                elif case == 'changed-requirement': Path(args[args.index('--requirement') + 1]).write_text('changed')
                elif case == 'invalid-yaml': write_script(root / 'dec/skills/dec-design/scripts/validate_dec_yaml.py', 'raise SystemExit(2)\n')
                elif case == 'missing-resource': (root / 'dec/skills/dec-implementation/references/input-contract.md').unlink()
                else: (root / 'opt/SKILL.md').write_text('---\nname: wrong\n---\n')
                self.require_blocked(args)
                self.assertFalse((root / 'tests-executed').exists())

    def test_testing_builds_wrapper_argv_without_running_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root, 'testing')
            (root / 'project/pom.xml').write_text('build fixture')
            args += ['--test-arg=./mvnw', '--test-arg=-q', '--test-arg=test',
                     '--report-dir', 'target/surefire-reports', '--input', 'pom.xml']
            packet = self.require_ready(args)
            action = next(x for x in packet['actions'] if x.get('executesTests'))
            self.assertEqual(action['cwd'], str((root / 'project').resolve()))
            self.assertEqual(action['argv'][-4:], ['--', './mvnw', '-q', 'test'])
            self.assertIn('--output', action['argv'])
            self.assertIn('--input', action['argv'])
            self.assertEqual(packet['next']['stage'], 'binding')
            self.assertFalse((root / 'tests-executed').exists())

    def test_testing_blocks_missing_argv_bad_paths_and_failed_preflight(self):
        for case in ('no-command', 'escaped-evidence', 'escaped-dependency', 'escaped-report', 'binding-failed'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args, *_ = self.fixture(root, 'testing')
                if case != 'no-command': args += ['--test-arg=./mvnw', '--test-arg=test']
                if case == 'escaped-evidence': args[args.index('--evidence') + 1] = str(root / 'outside.json')
                elif case == 'escaped-dependency': args += ['--input', '../design.yaml']
                elif case == 'escaped-report': args += ['--report-dir', '../reports']
                elif case == 'binding-failed': write_script(root / 'dec/skills/dec-implementation/scripts/validate_binding.py', 'raise SystemExit(3)\n')
                self.require_blocked(args)
                self.assertFalse((root / 'tests-executed').exists())

    def test_binding_preflights_strict_evidence_and_rechecks_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root, 'binding')
            packet = self.require_ready(args)
            strict = packet['verification'][0]['argv']
            for flag in ('--require-complete', '--require-tests', '--require-symbols',
                         '--require-evidence', '--require-ready', '--evidence'):
                self.assertIn(flag, strict)
            self.assertTrue((root / 'binding-called').exists())
            self.assertEqual(packet['next']['stage'], 'native-completion')

    def test_binding_failure_and_mid_preparation_invalidation_block(self):
        for case in ('failed-evidence', 'reopened', 'requirement-edited'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args, _, events, _ = self.fixture(root, 'binding')
                body = 'raise SystemExit(8)\n'
                if case == 'reopened':
                    body = ('import json\nfrom pathlib import Path\np=Path(' + repr(str(events)) +
                            ")\nd=json.loads(p.read_text()); d['events'].append({'type':'PHASE_REOPENED'}); p.write_text(json.dumps(d))\n")
                elif case == 'requirement-edited':
                    body = 'from pathlib import Path\nPath(' + repr(args[args.index('--requirement') + 1]) + ").write_text('changed')\n"
                write_script(root / 'dec/skills/dec-implementation/scripts/validate_binding.py', body)
                self.require_blocked(args)

    def test_write_scope_and_stale_ready_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root)
            self.require_ready(args)
            bad = args + ['--write-path', str(root / 'opt')]
            self.require_blocked(bad)
            markdown = (root / 'output/development-handoff.md').read_text()
            self.assertNotIn('write-binding', markdown)
            self.assertIn('BLOCKED', markdown)
            provider_args = args.copy()
            nested_provider = root / 'project/provider'
            (root / 'opt').rename(nested_provider)
            provider_args[provider_args.index('--opt-root') + 1] = str(nested_provider)
            self.require_blocked(provider_args + ['--write-path', str(nested_provider)])

    def test_output_cannot_overwrite_approval_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.fixture(root)
            output = root / 'output'
            output.mkdir()
            source = output / 'development-handoff.json'
            original = (root / 'approval.json').read_bytes()
            source.write_bytes(original)
            args[args.index('--design-approval') + 1] = str(source)
            result = subprocess.run([sys.executable, str(HANDOFF), *args], text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(source.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
