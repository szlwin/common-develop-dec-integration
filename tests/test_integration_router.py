"""Tests for the independent three-provider integration router."""

import json
import hashlib
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROUTER = ROOT / "scripts" / "integration_router.py"


def write_script(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/usr/bin/env python3\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class IntegrationRouterTests(unittest.TestCase):
    def run_router(self, *args):
        return subprocess.run([sys.executable, str(ROUTER), *args], text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)

    def test_design_routes_formal_provider_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dec = root / "dec"
            design = dec / "design.yaml"
            design.parent.mkdir(parents=True)
            design.write_text("kind: test\n", encoding="utf-8")
            write_script(dec / "skills/dec-design/scripts/validate_dec_yaml.py", "raise SystemExit(0)\n")
            write_script(dec / "skills/dec-design/scripts/yaml_to_xml.py", "raise SystemExit(0)\n")
            write_script(dec / "skills/dec-design/scripts/render_dec_graph.py",
                         "from pathlib import Path\nimport sys\nout=Path(sys.argv[-1]); out.mkdir(parents=True, exist_ok=True); (out/'index.html').write_text('ok')\n")
            output = root / "output"
            result = self.run_router("--stage", "design", "--dec-root", str(dec),
                                     "--design", str(design), "--output", str(output), "--render-html")
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads(result.stdout)
            self.assertEqual(summary["provider"], "dec-design")
            report = json.loads((output / "integration-route.json").read_text())
            self.assertEqual(report["status"], "PASSED")
            self.assertTrue((output / "design-html/index.html").is_file())
            self.assertEqual(report["phaseAction"]["stage"], "design")
            self.assertEqual(report["phaseAction"]["provider"], "dec-design")
            self.assertTrue(report["immutableInputs"])
            self.assertEqual(report["authorizedOutputs"], [str(output.resolve())])
            self.assertEqual(report["verificationCommands"],
                             ["dec-design.validate", "dec-design.xml-check", "dec-design.render-html"])
            self.assertRegex(report["generation"], r"^gen-[0-9a-f]{16}$")

    def implementation_fixture(self, root):
        """Offline CLI/scope fixtures, never evidence of a real native approval."""
        dec, opt, project = root / "dec", root / "opt", root / "project"
        task = root / "version/V_TEST/task/FEATURE-TEST"
        task.mkdir(parents=True)
        project.mkdir()
        design, binding, approval = root / "design.yaml", root / "binding.yaml", root / "approval.json"
        design.write_text("kind: test\n")
        binding.write_text("version: test\n")
        digest = hashlib.sha256(design.read_bytes()).hexdigest()
        requirement = task.parent.parent / "requirement/FEATURE-TEST/requirement.md"
        requirement.parent.mkdir(parents=True)
        requirement.write_text("reviewed requirements")
        (task / "traceability.json").write_text(json.dumps({"items": [{
            "status": "PENDING", "requirement_refs": ["version/V_TEST/requirement/FEATURE-TEST/requirement.md"],
            "requirement_source_digest": hashlib.sha256(requirement.read_bytes()).hexdigest(),
            "acceptance_criteria": ["AC-01"]}]}))
        scope = task / "evidence/objects/scope.json"
        scope.parent.mkdir(parents=True)
        scope.write_text(json.dumps({"schema": "common-develop-dec/review-scope/v1",
                                    "taskId": task.name, "designSourceKind": "dec-yaml-design",
                                    "sourceSha256": digest}))
        (task / "evidence/registry.jsonl").write_text(json.dumps({
            "evidence_id": "EVD-SCOPE", "type": "design_ref", "capture_mode": "SNAPSHOT",
            "ref": "evidence/objects/scope.json", "digest": hashlib.sha256(scope.read_bytes()).hexdigest()}) + "\n")
        payload = {"schema": "common-develop-dec/design-approval/v1", "phase": "design",
                   "status": "PASSED", "provenance": "native-export", "design_path": str(design.resolve()),
                   "design_sha256": digest, "producer": "DesignAgent", "reviewer": "DesignReviewAgent",
                   "evidence_ids": ["EVD-SCOPE"], "stage_outcome_id": "SO-DESIGN-1",
                   "finalization_event_id": "TE-1"}
        approval.write_text(json.dumps(payload))
        validation = root / "validation.json"
        events = root / "events.json"
        validation.write_text(json.dumps({"status": "PASSED", "schemaVersion": 2, "errors": []}))
        events.write_text(json.dumps({"events": [{"type": "STAGE_OUTCOME_FINALIZED", "event_id": "TE-1",
            "payload": {"outcome": {"id": "SO-DESIGN-1", "phase": "design", "status": "PASSED",
                "output_revision": "sha256:" + digest, "produced_by_agent": "DesignAgent",
                "input_revisions": {"requirement_analysis": "REQ-1"}, "evidence_ids": ["EVD-SCOPE"]}}}]}))
        write_script(opt / "scripts/long_task.py",
                     "import sys\nfrom pathlib import Path\nprint(Path(" + repr(str(validation)) +
                     " if sys.argv[1]=='validate' else " + repr(str(events)) + ").read_text())\n")
        (opt / "SKILL.md").write_text("---\nname: common-develop-opt\n---\n")
        write_script(dec / "skills/dec-implementation/scripts/validate_binding.py",
                     "from pathlib import Path\nPath(" + repr(str(root / "binding-called")) + ").touch()\n")
        args = ["--stage", "implementation", "--dec-root", str(dec), "--design", str(design),
                "--binding", str(binding), "--design-approval", str(approval), "--project-root", str(project),
                "--opt-root", str(opt), "--task-dir", str(task), "--output", str(root / "output")]
        return args, payload, validation, events, task, approval

    def test_native_handoff_is_checked_before_and_after_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.implementation_fixture(root)
            result = self.run_router(*args)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            report = json.loads((root / "output/integration-route.json").read_text())
            self.assertTrue(report["nativeApprovalVerified"])
            self.assertEqual(len(report["commands"]), 5)
            self.assertEqual(report["artifacts"][1]["native"]["reviewedDecScopeEvidenceId"], "EVD-SCOPE")
            self.assertEqual(report["phaseAction"]["stage"], "implementation")
            self.assertEqual(report["verificationCommands"],
                             ["dec-implementation.binding-validate"])

    def test_rejects_invalid_native_handoffs_before_binding(self):
        for case in ("external", "stale-digest", "pending", "review-failed", "reopened", "superseded",
                     "event-id", "outcome-id", "evidence", "scope-tampered", "skill-scope",
                     "revision", "producer", "malformed", "native-exit", "native-invalid-json",
                     "requirements-changed"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args, payload, validation, events, task, approval = self.implementation_fixture(root)
                event_data = json.loads(events.read_text())
                outcome = event_data["events"][0]["payload"]["outcome"]
                if case == "external": payload["provenance"] = "external-approved"
                elif case == "stale-digest": payload["design_sha256"] = "0" * 64
                elif case == "pending": event_data["events"] = []
                elif case == "review-failed": validation.write_text('{"status":"FAILED","errors":["review pending"]}')
                elif case == "reopened": event_data["events"].append({"type": "PHASE_REOPENED"})
                elif case == "superseded": event_data["events"].append({"type": "STAGE_OUTCOME_SUPERSEDED", "payload": {"outcome": {"id": "SO-DESIGN-1"}}})
                elif case == "event-id": payload["finalization_event_id"] = "TE-OLD"
                elif case == "outcome-id": payload["stage_outcome_id"] = "SO-OLD"
                elif case == "evidence": payload["evidence_ids"] = ["EVD-FAKE"]
                elif case == "scope-tampered": (task / "evidence/objects/scope.json").write_text('{}')
                elif case == "skill-scope":
                    scope = task / "evidence/objects/scope.json"
                    data = json.loads(scope.read_text()); data["designSourceKind"] = "skill-design"
                    scope.write_text(json.dumps(data))
                    registry = task / "evidence/registry.jsonl"
                    row = json.loads(registry.read_text()); row["digest"] = hashlib.sha256(scope.read_bytes()).hexdigest()
                    registry.write_text(json.dumps(row))
                elif case == "revision": outcome["output_revision"] = "OLD"
                elif case == "producer": outcome["produced_by_agent"] = "OtherAgent"
                elif case == "native-exit":
                    write_script(root / "opt/scripts/long_task.py", "raise SystemExit(9)\n")
                elif case == "native-invalid-json": validation.write_text('not JSON')
                elif case == "requirements-changed":
                    (task.parent.parent / "requirement/FEATURE-TEST/requirement.md").write_text('changed')
                events.write_text(json.dumps(event_data))
                approval.write_text(json.dumps([] if case == "malformed" else payload))
                result = self.run_router(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((root / "binding-called").exists())
                report = json.loads((root / "output/integration-route.json").read_text())
                self.assertEqual(report["status"], "BLOCKED")
                self.assertTrue(report["blockers"])

    def test_binding_failure_and_postcheck_invalidation_block(self):
        for case in ("binding-failed", "reopen-during-binding", "design-changed", "approval-changed"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args, _, _, events, _, approval = self.implementation_fixture(root)
                body = "raise SystemExit(7)\n"
                if case == "reopen-during-binding":
                    body = "import json\nfrom pathlib import Path\np=Path(" + repr(str(events)) + ")\nd=json.loads(p.read_text()); d['events'].append({'type':'PHASE_REOPENED'}); p.write_text(json.dumps(d))\n"
                elif case == "design-changed":
                    body = "from pathlib import Path\nPath(" + repr(str(root / "design.yaml")) + ").write_text('changed')\n"
                elif case == "approval-changed":
                    body = "from pathlib import Path\np=Path(" + repr(str(approval)) + "); p.write_text(p.read_text()+' ')\n"
                write_script(root / "dec/skills/dec-implementation/scripts/validate_binding.py", body)
                result = self.run_router(*args)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                report = json.loads((root / "output/integration-route.json").read_text())
                self.assertEqual(report["status"], "BLOCKED")

    def test_blocked_rerun_replaces_previous_success_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, _, _, events, _, _ = self.implementation_fixture(root)
            self.assertEqual(self.run_router(*args).returncode, 0)
            events.write_text('{"events":[]}')
            self.assertEqual(self.run_router(*args).returncode, 1)
            report = json.loads((root / "output/integration-route.json").read_text())
            self.assertEqual(report["status"], "BLOCKED")
            self.assertNotIn("nativeApprovalVerified", report)

    def test_output_inside_external_design_tree_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.implementation_fixture(root)
            design = root / "external-design"
            design.mkdir()
            args[args.index("--design")+1] = str(design)
            args[args.index("--output")+1] = str(design / "output")
            result = self.run_router(*args)
            self.assertEqual(result.returncode, 2)
            self.assertFalse((design / "output").exists())

    def test_implementation_requires_native_provider_and_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, *_ = self.implementation_fixture(root)
            for flag in ("--opt-root", "--task-dir", "--design-approval"):
                incomplete = args.copy(); index = incomplete.index(flag); del incomplete[index:index+2]
                result = self.run_router(*incomplete)
                self.assertEqual(result.returncode, 2)
                self.assertIn(flag[2:].replace('-', '_'), result.stderr)

    def test_workflow_requires_provider_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = root / "opt"
            task = root / "task"
            task.mkdir()
            (opt / "scripts").mkdir(parents=True)
            (opt / "SKILL.md").write_text("---\nname: wrong\n---\n", encoding="utf-8")
            write_script(opt / "scripts/long_task.py", "raise SystemExit(0)\n")
            result = self.run_router("--stage", "workflow", "--opt-root", str(opt),
                                     "--task-dir", str(task), "--output", str(root / "output"))
            self.assertEqual(result.returncode, 1)
            self.assertIn("provider identity mismatch", (root / "output/integration-route.json").read_text())

    def test_workflow_records_validation_and_event_queries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = root / "opt"
            task = root / "task"
            task.mkdir()
            (opt / "scripts").mkdir(parents=True)
            (opt / "SKILL.md").write_text("---\nname: common-develop-opt\n---\n", encoding="utf-8")
            write_script(opt / "scripts/long_task.py",
                         "import json\nprint(json.dumps({'status':'PASSED','events':[]}))\n")
            result = self.run_router("--stage", "workflow", "--opt-root", str(opt),
                                     "--task-dir", str(task), "--output", str(root / "output"))
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads((root / "output/integration-route.json").read_text())
            self.assertEqual(report["status"], "PASSED")
            self.assertEqual([c["name"] for c in report["commands"]], [
                "common-develop-opt.task-validate", "common-develop-opt.task-events"
            ])

    def test_output_inside_provider_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dec = root / "dec"
            design = dec / "design.yaml"
            design.parent.mkdir(parents=True)
            design.write_text("kind: test\n", encoding="utf-8")
            result = self.run_router("--stage", "design", "--dec-root", str(dec),
                                     "--design", str(design), "--output", str(dec / "output"))
            self.assertEqual(result.returncode, 2)
            self.assertIn("outside provider root", result.stderr)


if __name__ == "__main__":
    unittest.main()
