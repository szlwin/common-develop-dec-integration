"""Anti-corruption checks for the public integration Skill contract.

These checks keep the instructions, provider entrypoints and manual CI inputs
in sync. They intentionally inspect only public ``--help`` surfaces and text
contracts; they do not run an upstream provider or claim native approval.
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
WORKFLOW = ROOT / ".github/workflows/p0-native-positive.yml"


def cli_options(script: str) -> set[str]:
    result = subprocess.run(
        [sys.executable, str(ROOT / script), "--help"],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(f"{script} --help failed:\n{result.stdout}\n{result.stderr}")
    return set(re.findall(r"(?<![A-Za-z0-9_])(--[a-z][a-z0-9-]*)", result.stdout))


class SkillContractTests(unittest.TestCase):
    def test_description_matches_skill_discovery_scope(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("\n---\n", 1)[0]
        match = re.search(r"(?m)^description:\s*(.+)$", frontmatter)
        self.assertIsNotNone(match)
        description = match.group(1)
        for phrase in (
            "requirements", "design", "implementation", "testing", "binding",
            "scripts/development_handoff.py", "scripts/integration_router.py",
            "common-develop-opt", "dec-design", "dec-implementation", "P0",
            "不代行", "Review", "Provider",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, description)

    def test_documented_provider_commands_and_flags_match_cli(self):
        skill = SKILL.read_text(encoding="utf-8")
        contracts = {
            "scripts/integration_router.py": {
                "--stage", "--output", "--opt-root", "--task-dir", "--dec-root",
                "--design", "--design-approval", "--binding", "--project-root",
                "--render-html", "--require-complete",
            },
            "scripts/p0_integration.py": {
                "--dec-root", "--output", "--gate", "--demo-fixture-gate",
                "--native-opt-root", "--native-task-dir", "--dual-binding",
                "--skill-task-dir", "--skill-design-source", "--static-only",
            },
            "scripts/check_dual_source_binding.py": {
                "--binding", "--opt-root", "--skill-task-dir", "--dec-task-dir",
                "--skill-design-source", "--dec-root",
            },
            "scripts/check_dual_source_positive_evidence.py": {"--output"},
            "scripts/check_native_positive_evidence.py": {"--output"},
        }
        for script, expected in contracts.items():
            with self.subTest(script=script):
                self.assertIn(script, skill)
                options = cli_options(script)
                self.assertTrue(expected <= options, sorted(expected - options))
                self.assertTrue(expected <= set(re.findall(r"--[a-z][a-z0-9-]*", skill)))

    def test_workflow_inputs_match_skill_contract_and_environment_mapping(self):
        skill = SKILL.read_text(encoding="utf-8")
        workflow = WORKFLOW.read_text(encoding="utf-8")
        names = {
            "gate_path", "dual_binding_path", "skill_task_dir",
            "dec_task_dir", "skill_design_source",
        }
        for name in names:
            with self.subTest(name=name):
                self.assertRegex(workflow, rf"(?m)^\s+{re.escape(name)}:\s*$")
                self.assertIn(f"inputs.{name}", workflow)
                self.assertIn(name, skill)

    def test_handoff_entrypoint_flags_are_stable(self):
        skill = SKILL.read_text(encoding="utf-8")
        options = cli_options("scripts/development_handoff.py")
        documented = {
            "--stage", "--opt-root", "--task-dir", "--project-root", "--requirement",
            "--output", "--dec-root", "--design", "--design-approval", "--binding",
            "--evidence", "--write-path", "--design-id", "--kind", "--test-arg",
            "--report-dir", "--input",
        }
        self.assertTrue(documented <= options, sorted(documented - options))
        self.assertTrue(documented <= set(re.findall(r"--[a-z][a-z0-9-]*", skill + (ROOT / "docs/development-handoff.md").read_text(encoding="utf-8"))))


if __name__ == "__main__":
    unittest.main()
