#!/usr/bin/env python3
"""Independent three-provider router for common-develop/DEC integration.

The router is the integration Skill's own orchestration layer.  It consumes
the public command surfaces of common-develop-opt, dec-design, and
dec-implementation; it does not copy their lifecycle or design semantics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


try:
    from native_gate import (native_commands, interpret_native_evidence,
                             require_native_dec_review_scope, require_p0_current_requirement_trace)
except ImportError:
    from scripts.native_gate import (native_commands, interpret_native_evidence,
                                     require_native_dec_review_scope, require_p0_current_requirement_trace)


VERSION = "common-develop-dec/integration/v1"
MAX_CAPTURE = 4096


class RouterError(ValueError):
    """An invalid integration input or provider contract."""


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8", errors="replace")).hexdigest()


def _content_digest(path: Path) -> str:
    """Content-address a file or directory without parsing provider formats."""
    if path.is_symlink():
        raise RouterError(f"symlinked design input is not allowed: {path}")
    if path.is_file():
        return hashlib.sha256(path.read_bytes()).hexdigest()
    entries: List[bytes] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise RouterError(f"symlinked design input is not allowed: {item}")
        if not item.is_file():
            continue
        relative = item.relative_to(path).as_posix().encode("utf-8")
        entries.append(relative + b"\0" + hashlib.sha256(item.read_bytes()).digest())
    return hashlib.sha256(b"".join(entries)).hexdigest()


def _resolve(path: Path, label: str, *, directory: bool = False) -> Path:
    value = path.expanduser().resolve()
    if not value.exists():
        raise RouterError(f"missing {label}: {value}")
    if directory and not value.is_dir():
        raise RouterError(f"{label} is not a directory: {value}")
    if not directory and not value.is_file():
        raise RouterError(f"{label} is not a file: {value}")
    return value


def _resolve_path(path: Path, label: str) -> Path:
    """Resolve a canonical source that may be a file or a directory."""
    if path.expanduser().is_symlink():
        raise RouterError(f"symlinked design input is not allowed: {path}")
    value = path.expanduser().resolve()
    if not value.exists():
        raise RouterError(f"missing {label}: {value}")
    if not value.is_file() and not value.is_dir():
        raise RouterError(f"{label} is neither a file nor a directory: {value}")
    return value


def _require_file(root: Path, relative: str, label: str) -> Path:
    path = root / relative
    if not path.is_file():
        raise RouterError(f"{label} entrypoint missing: {path}")
    return path.resolve()


def _output_dir(path: Path, provider_roots: Sequence[Path]) -> Path:
    output = path.expanduser().resolve()
    for root in provider_roots:
        try:
            output.relative_to(root)
        except ValueError:
            continue
        raise RouterError(f"output must be outside provider root: {output}")
    output.mkdir(parents=True, exist_ok=True)
    return output


def _record_command(name: str, argv: Sequence[str], cwd: Path, *, parse_json: bool = False) -> Dict[str, Any]:
    completed = subprocess.run(
        list(argv),
        cwd=str(cwd),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    stdout = completed.stdout or ""
    stderr = completed.stderr or ""
    record = {
        "name": name,
        "argv": list(argv),
        "cwd": str(cwd),
        "returncode": completed.returncode,
        "stdout_sha256": _sha256(stdout),
        "stderr_sha256": _sha256(stderr),
        "stdout_tail": stdout[-MAX_CAPTURE:],
        "stderr_tail": stderr[-MAX_CAPTURE:],
    }
    if parse_json:
        try:
            record["_parsed_json"] = json.loads(stdout)
        except json.JSONDecodeError:
            record["_parsed_json"] = None
    return record


def _write_report(output: Path, report: Dict[str, Any]) -> Path:
    report_path = output / "integration-route.json"
    temporary = report_path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, report_path)
    return report_path


def _verify_design_approval(approval: Path, design: Path, opt_root: Path,
                            task_dir: Path, report: Dict[str, Any], label: str) -> Dict[str, Any]:
    approval = _resolve(approval, "design approval", directory=False)
    body = approval.read_bytes()
    try:
        payload = json.loads(body)
    except (ValueError, UnicodeError) as exc:
        raise RouterError("design approval is not valid JSON") from exc
    required = {"schema", "phase", "status", "provenance", "design_path",
                "design_sha256", "producer", "reviewer", "evidence_ids",
                "stage_outcome_id", "finalization_event_id"}
    if not isinstance(payload, dict) or set(payload) != required:
        raise RouterError("design approval requires exact fields: " + ", ".join(sorted(required)))
    if payload["schema"] != "common-develop-dec/design-approval/v1":
        raise RouterError("unsupported design approval schema")
    if payload["phase"] != "design" or payload["status"] != "PASSED":
        raise RouterError("design approval is not a PASSED design outcome")
    if payload["provenance"] != "native-export":
        raise RouterError("design approval requires native-export provenance; self-declarations are insufficient")
    for field in required - {"evidence_ids"}:
        if not isinstance(payload[field], str) or not payload[field].strip():
            raise RouterError("invalid design approval field: " + field)
    evidence = payload["evidence_ids"]
    if (not isinstance(evidence, list) or not evidence
            or any(not isinstance(item, str) or not item.strip() for item in evidence)
            or len(evidence) != len(set(evidence))):
        raise RouterError("design approval requires unique nonempty evidence IDs")
    if payload["producer"] == payload["reviewer"]:
        raise RouterError("design approval is self-reviewed")
    if not Path(payload["design_path"]).is_absolute() or Path(payload["design_path"]).resolve() != design:
        raise RouterError("design approval path does not match implementation input")
    actual_digest = _content_digest(design)
    if payload["design_sha256"] != actual_digest:
        raise RouterError("design approval digest does not match current design input")

    # Query the actual provider. JSON fields alone never authorize the handoff.
    facts = {}
    for kind, command in native_commands(opt_root, task_dir).items():
        result = _record_command(label + ".native-" + kind, command, opt_root, parse_json=True)
        facts[kind] = result.pop("_parsed_json", None)
        report["commands"].append(result)
        if result["returncode"] != 0:
            raise RouterError("native " + kind + " query failed")
    gate = {"revision": "sha256:" + actual_digest, "producer": payload["producer"]}
    native = interpret_native_evidence(facts["validate"], facts["events"], gate)
    if (native["stageOutcomeId"] != payload["stage_outcome_id"]
            or native["eventId"] != payload["finalization_event_id"]):
        raise RouterError("approval does not identify the current native finalization")
    if set(native["evidenceIds"]) != set(evidence):
        raise RouterError("approval Evidence IDs differ from finalized native Evidence")
    native["currentRequirementTraceSha256"] = require_p0_current_requirement_trace(task_dir)
    native["reviewedDecScopeEvidenceId"] = require_native_dec_review_scope(
        task_dir, gate, native, expected_digest=actual_digest)
    return {
        "path": str(approval), "sha256": hashlib.sha256(body).hexdigest(),
        "design_sha256": actual_digest, "native": native,
        "nativeOptRoot": str(opt_root), "nativeTaskDir": str(task_dir),
    }


def _base_report(stage: str) -> Dict[str, Any]:
    return {
        "schema": VERSION,
        "stage": stage,
        "status": "BLOCKED",
        "provider": None,
        "phaseAction": {"stage": stage},
        "immutableInputs": [],
        "authorizedOutputs": [],
        "verificationCommands": [],
        "generation": "gen-" + _sha256(stage)[:16],
        "commands": [],
        "artifacts": [],
        "blockers": [],
    }


def _set_report_contract(report: Dict[str, Any], *, provider: str,
                         inputs: Sequence[Dict[str, str]],
                         outputs: Sequence[Path],
                         verification_commands: Sequence[str]) -> None:
    """Attach the common phase handoff contract to every route result.

    The contract is deliberately data-only: it records immutable source
    digests and the caller's already-authorized output boundary.  It never
    creates lifecycle approval or grants a new write permission.
    """
    normalized_inputs = [
        {"path": str(item["path"]), "sha256": str(item["sha256"])}
        for item in inputs
    ]
    normalized_outputs = [str(Path(item).expanduser().resolve()) for item in outputs]
    report["phaseAction"] = {"stage": report["stage"], "provider": provider}
    report["immutableInputs"] = normalized_inputs
    report["authorizedOutputs"] = normalized_outputs
    report["verificationCommands"] = list(verification_commands)
    seed = {
        "stage": report["stage"],
        "provider": provider,
        "inputs": normalized_inputs,
        "outputs": normalized_outputs,
        "verificationCommands": list(verification_commands),
    }
    report["generation"] = "gen-" + _sha256(json.dumps(seed, sort_keys=True))[:16]


def route_workflow(opt_root: Path, task_dir: Path, output: Path) -> Dict[str, Any]:
    report = _base_report("workflow")
    report["provider"] = "common-develop-opt"
    opt_root = _resolve(opt_root, "common-develop-opt root", directory=True)
    task_dir = _resolve(task_dir, "common-develop task directory", directory=True)
    _set_report_contract(report, provider=report["provider"],
                         inputs=[{"path": str(task_dir), "sha256": _content_digest(task_dir)}],
                         outputs=[output],
                         verification_commands=["common-develop-opt.task-validate",
                                                "common-develop-opt.task-events"])
    skill = _require_file(opt_root, "SKILL.md", "common-develop-opt")
    if "name: common-develop-opt" not in skill.read_text(encoding="utf-8"):
        raise RouterError(f"provider identity mismatch: {skill}")
    cli = _require_file(opt_root, "scripts/long_task.py", "common-develop-opt")
    command = [sys.executable, str(cli), "validate", "-g", "ProjectManagerAgent",
               "--task-dir", str(task_dir), "--json"]
    result = _record_command("common-develop-opt.task-validate", command, opt_root, parse_json=True)
    validation_payload = result.pop("_parsed_json", None)
    report["commands"].append(result)
    if result["returncode"] != 0:
        report["blockers"].append("common-develop-opt task validation failed")
        return report
    if not isinstance(validation_payload, dict) or validation_payload.get("status") != "PASSED":
        report["blockers"].append("common-develop-opt task validation returned an invalid status payload")
        return report
    events_command = [sys.executable, str(cli), "task-events", "-g", "ProjectManagerAgent",
                      "--task-dir", str(task_dir), "--include-archive", "--json"]
    events = _record_command("common-develop-opt.task-events", events_command, opt_root, parse_json=True)
    events_payload = events.pop("_parsed_json", None)
    report["commands"].append(events)
    report["artifacts"].append({"type": "task-dir", "path": str(task_dir)})
    if events["returncode"] != 0:
        report["blockers"].append("common-develop-opt task-events query failed")
        return report
    if not isinstance(events_payload, dict) or not isinstance(events_payload.get("events"), list):
        report["blockers"].append("common-develop-opt task-events returned an invalid payload")
        return report
    report["status"] = "PASSED"
    report["handoff"] = "validation-only; finalized lifecycle approval must be verified by the provider"
    return report


def route_design(dec_root: Path, design: Path, output: Path, render_html: bool) -> Dict[str, Any]:
    report = _base_report("design")
    report["provider"] = "dec-design"
    dec_root = _resolve(dec_root, "DEC root", directory=True)
    design = _resolve_path(design, "DEC design source")
    scripts = dec_root / "skills/dec-design/scripts"
    validate = _require_file(scripts, "validate_dec_yaml.py", "dec-design")
    yaml_to_xml = _require_file(scripts, "yaml_to_xml.py", "dec-design")
    commands = [
        ("dec-design.validate", [sys.executable, str(validate), str(design)]),
        ("dec-design.xml-check", [sys.executable, str(yaml_to_xml), str(design), "--check"]),
    ]
    if render_html:
        renderer = _require_file(scripts, "render_dec_graph.py", "dec-design")
        html = output / "design-html"
        commands.append(("dec-design.render-html", [sys.executable, str(renderer), str(design), "-o", str(html)]))
        report["artifacts"].append({"type": "generated-html", "path": str(html)})
    design_inputs = []
    if design.exists():
        design_inputs.append({"path": str(design), "sha256": _content_digest(design)})
    _set_report_contract(report, provider=report["provider"], inputs=design_inputs,
                         outputs=[output],
                         verification_commands=[name for name, _ in commands])
    for name, command in commands:
        result = _record_command(name, command, dec_root)
        report["commands"].append(result)
        if result["returncode"] != 0:
            report["blockers"].append(f"{name} failed")
            return report
    report["artifacts"].insert(0, {"type": "canonical-yaml", "path": str(design)})
    report["status"] = "PASSED"
    return report


def route_implementation(dec_root: Path, design: Path, binding: Path,
                         project_root: Path, approval: Path, output: Path,
                         require_complete: bool, opt_root: Path, task_dir: Path,
                         report: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    report = report if report is not None else _base_report("implementation")
    report["provider"] = "dec-implementation"
    dec_root = _resolve(dec_root, "DEC root", directory=True)
    design = _resolve_path(design, "approved DEC design source")
    binding = _resolve(binding, "implementation binding", directory=False)
    project_root = _resolve(project_root, "implementation project root", directory=True)
    opt_root = _resolve(opt_root, "common-develop-opt root", directory=True)
    task_dir = _resolve(task_dir, "native design task", directory=True)
    _set_report_contract(
        report, provider=report["provider"],
        inputs=[{"path": str(design), "sha256": _content_digest(design)},
                {"path": str(binding), "sha256": _content_digest(binding)},
                {"path": str(task_dir), "sha256": _content_digest(task_dir)}],
        outputs=[output],
        verification_commands=["dec-implementation.binding-validate"],
    )
    approval = _resolve(approval, "design approval", directory=False)
    approval_record = _verify_design_approval(approval, design, opt_root, task_dir, report, "before")
    # The locator itself is an immutable input: changing its bytes during or
    # after the Provider check must invalidate this route generation.
    _set_report_contract(
        report, provider=report["provider"],
        inputs=[{"path": str(design), "sha256": _content_digest(design)},
                {"path": str(binding), "sha256": _content_digest(binding)},
                {"path": str(approval), "sha256": _content_digest(approval)},
                {"path": str(task_dir), "sha256": _content_digest(task_dir)}],
        outputs=[output],
        verification_commands=["dec-implementation.binding-validate"],
    )
    validator = _require_file(dec_root / "skills/dec-implementation/scripts", "validate_binding.py", "dec-implementation")
    command = [sys.executable, str(validator), "--design", str(design), "--binding", str(binding),
               "--project-root", str(project_root)]
    if require_complete:
        command.append("--require-complete")
    result = _record_command("dec-implementation.binding-validate", command, dec_root)
    report["commands"].append(result)
    report["artifacts"].extend([
        {"type": "canonical-yaml", "path": str(design)},
        {"type": "design-approval", **approval_record},
        {"type": "implementation-binding", "path": str(binding)},
    ])
    if result["returncode"] != 0:
        report["blockers"].append("dec-implementation binding validation failed")
        return report
    after = _verify_design_approval(approval, design, opt_root, task_dir, report, "after")
    if after != approval_record:
        raise RouterError("design approval or native evidence changed during Binding validation")
    report["nativeApprovalVerified"] = True
    report["status"] = "PASSED"
    return report


def run(args: argparse.Namespace) -> Dict[str, Any]:
    roots = []
    if args.opt_root:
        roots.append(Path(args.opt_root).expanduser().resolve())
    if args.dec_root:
        roots.append(Path(args.dec_root).expanduser().resolve())
    for value in (args.design, args.task_dir, args.project_root):
        if value and Path(value).expanduser().is_dir():
            roots.append(Path(value).expanduser().resolve())
    output = _output_dir(Path(args.output), roots)
    report = _base_report(args.stage)
    report["provider"] = {"workflow": "common-develop-opt", "design": "dec-design",
                          "implementation": "dec-implementation"}[args.stage]
    try:
        if args.stage == "workflow":
            report = route_workflow(Path(args.opt_root), Path(args.task_dir), output)
        elif args.stage == "design":
            report = route_design(Path(args.dec_root), Path(args.design), output, args.render_html)
        else:
            # Keep the report on preflight failures; an old PASSED report must not survive.
            report = route_implementation(Path(args.dec_root), Path(args.design), Path(args.binding),
                                          Path(args.project_root), Path(args.design_approval), output,
                                          args.require_complete, Path(args.opt_root), Path(args.task_dir),
                                          report=report)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        report["status"] = "BLOCKED"
        report["blockers"].append(str(exc))
    report["output"] = str(output)
    report["report"] = str(output / "integration-route.json")
    _write_report(output, report)
    return report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Route integration work to the three independent providers")
    parser.add_argument("--stage", choices=("workflow", "design", "implementation"), required=True)
    parser.add_argument("--output", required=True, help="report/output directory outside provider roots")
    parser.add_argument("--opt-root", help="common-develop-opt package root (workflow/implementation)")
    parser.add_argument("--task-dir", help="native task directory (workflow/implementation)")
    parser.add_argument("--dec-root", help="doc-eq-code-Dgremlin-skills checkout (design/implementation stage)")
    parser.add_argument("--design", help="canonical DEC YAML file")
    parser.add_argument("--design-approval", help="external approved design JSON (implementation stage)")
    parser.add_argument("--binding", help="implementation-binding.yaml (implementation stage)")
    parser.add_argument("--project-root", help="real implementation project root (implementation stage)")
    parser.add_argument("--render-html", action="store_true", help="generate DEC HTML in the output directory")
    parser.add_argument("--require-complete", action="store_true", help="require every Design ID to be bound")
    args = parser.parse_args(argv)
    try:
        required = {
            "workflow": ("opt_root", "task_dir"),
            "design": ("dec_root", "design"),
            "implementation": ("dec_root", "design", "design_approval", "binding", "project_root", "opt_root", "task_dir"),
        }[args.stage]
        missing = [name for name in required if not getattr(args, name)]
        if missing:
            error = f"missing arguments for {args.stage}: {', '.join(missing)}"
            roots = [Path(path).expanduser().resolve() for path in (args.opt_root, args.dec_root) if path]
            output = _output_dir(Path(args.output), roots)
            blocked = _base_report(args.stage)
            blocked["blockers"].append(error)
            _write_report(output, blocked)
            raise RouterError(error)
        report = run(args)
        print(json.dumps({"status": report["status"], "stage": report["stage"],
                          "provider": report["provider"], "report": report["report"]}, ensure_ascii=False))
        return 0 if report["status"] == "PASSED" else 1
    except (RouterError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
