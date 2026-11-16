#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from dataclasses import replace
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from textwrap import dedent
from unittest import mock

try:
    from scripts.test_support.process_contract_fixtures import run_zsh_fixture
    from scripts.test_contract_authority_support import AuthorityFixture, commit_all, write
except ModuleNotFoundError:
    from test_support.process_contract_fixtures import run_zsh_fixture
    from test_contract_authority_support import AuthorityFixture, commit_all, write


MODULE_PATH = Path(__file__).with_name("codex_session_context.py")
SPEC = importlib.util.spec_from_file_location("codex_session_context", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)

REPO_ROOT = MODULE_PATH.parent.parent


def _write_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CodexSessionContextTests(unittest.TestCase):
    def _fake_stats_script(self, root: Path, text: str) -> Path:
        script = root / "fake_stats.py"
        _write_file(
            script,
            dedent(
                f"""\
                #!/usr/bin/env python3
                import sys
                if "--sid" not in sys.argv:
                    raise SystemExit(2)
                print({text!r})
                """
            ),
        )
        return script

    def test_markdown_prefers_env_and_continued_relation_for_existing_plan_section(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            plan_path = root / "docs/plans/fixture.md"
            _write_file(
                plan_path,
                "# Plan: fixture\n\n## Plan provenance / session context\n- Relation: `created-here`\n",
            )
            _write_file(root / ".planveyor.session.coder", "# session\nsid-123\n")
            stats_script = self._fake_stats_script(
                root,
                "parent_thread_id=parent-456\noriginator=codex_exec\nsource=exec\n",
            )
            env = {
                "ROLE": "Coder",
                "CODEX_THREAD_ID": "thread-123",
            }

            with mock.patch.dict(os.environ, env, clear=False):
                args = MODULE.parse_args(
                    [
                        "--root",
                        str(root),
                        "--plan-path",
                        str(plan_path),
                        "--stats-script",
                        str(stats_script),
                        "--captured-at",
                        "2026-03-30T03:00:00Z",
                    ]
                )
                context = MODULE.collect_context(args)
                rendered = MODULE.render_markdown(context, section="plan")

        self.assertEqual(context.relation, "continued-here")
        self.assertEqual(context.thread_id, "thread-123")
        self.assertEqual(context.parent_thread_id, "parent-456")
        self.assertEqual(context.session_sid, "sid-123")
        self.assertEqual(context.launch_surface, "codex-cli")
        self.assertEqual(context.captured_from, "env")
        self.assertIn("## Plan provenance / session context", rendered)
        self.assertIn("- Session SID: `<REDACTED>`", rendered)
        self.assertIn("- Captured at: `2026-03-30T03:00:00Z`", rendered)

    def test_kv_uses_wrapper_receipt_when_env_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            receipt_path = root / ".planveyor.run_receipt.manager_custom_pipeline"
            _write_file(
                receipt_path,
                dedent(
                    """\
                    thread_id=thread-from-receipt
                    parent_thread_id=parent-from-receipt
                    launch_surface=codex_exec
                    pipeline_mode=manager_custom_pipeline
                    """
                ),
            )
            with mock.patch.dict(
                os.environ,
                {"CODEX_THREAD_ID": "", "CODEX_PARENT_THREAD_ID": "", "ROLE": ""},
                clear=False,
            ):
                args = MODULE.parse_args(
                    [
                        "--root",
                        str(root),
                        "--run-receipt-path",
                        str(receipt_path),
                        "--format",
                        "kv",
                        "--captured-at",
                        "2026-03-30T03:10:00Z",
                    ]
                )
                context = MODULE.collect_context(args)
                rendered = MODULE.render_kv(context)

        self.assertEqual(context.thread_id, "thread-from-receipt")
        self.assertEqual(context.parent_thread_id, "parent-from-receipt")
        self.assertEqual(context.launch_surface, "manager-custom-pipeline")
        self.assertEqual(context.captured_from, "wrapper-session-file")
        self.assertIn("thread_id=thread-from-receipt", rendered)
        self.assertIn("launch_surface=manager-custom-pipeline", rendered)
        markdown = MODULE.render_markdown(context, section="plan")
        self.assertIn("- Thread ID: `<REDACTED>`", markdown)
        self.assertIn("- Parent thread ID: `<REDACTED>`", markdown)

    def test_packet_section_uses_imported_from_packet_subset(self) -> None:
        args = MODULE.parse_args(
            [
                "--packet-path",
                "docs/rollout_packets/example.md",
                "--thread-id",
                "thread-packet",
                "--session-sid",
                "sid-packet",
                "--launch-surface",
                "codex-cli",
                "--captured-from",
                "packet-import",
                "--captured-at",
                "2026-03-30T03:20:00Z",
            ]
        )
        context = MODULE.collect_context(args)
        rendered = MODULE.render_markdown(context, section="packet")

        self.assertEqual(context.relation, "imported-from-packet")
        self.assertIn("## Source provenance", rendered)
        self.assertNotIn("Parent thread ID", rendered)
        self.assertIn("Target import expectation", rendered)
        self.assertIn("- Thread ID: `<REDACTED>`", rendered)
        self.assertIn("- Session SID: `<REDACTED>`", rendered)

    def test_markdown_masks_uuid_and_opaque_values_with_section_field_parity(self) -> None:
        values = (
            "-".join(("f" * 8, "e" * 4, "4" + "d" * 3, "8" + "c" * 3, "b" * 12)),
            ":".join(("synthetic", "provider", "fixture", "value")),
        )
        values += tuple("N/A (why=receipt unavailable for " + value + " unavailable)" for value in values)
        values += ("N/A (why=not exposed by env, wrapper receipts, or session stats) " + values[0],)
        fields = ["Thread ID", "Parent thread ID", "Session SID"]
        for value in values:
            with tempfile.TemporaryDirectory() as tmpdir, mock.patch.dict(os.environ, {}, clear=True):
                args = MODULE.parse_args([
                    "--root", tmpdir, "--thread-id", value, "--parent-thread-id", value,
                    "--session-sid", value, "--stats-script", str(Path(tmpdir) / "absent.py"),
                    "--captured-at", "2026-11-15T01:00:00Z", "--captured-from", "manual-owner",
                ])
                context = MODULE.collect_context(args)
                self.assertTrue(all(getattr(context, key) == value for key in ("thread_id", "parent_thread_id", "session_sid")))
                self.assertTrue(json.loads(json.dumps(MODULE.asdict(context)))["thread_id"] == value)
                self.assertTrue(all(f"{key}={value}" in MODULE.render_kv(context)
                                    for key in ("thread_id", "parent_thread_id", "session_sid")))
                if value.startswith("N/A (why="):
                    with self.subTest(surface="cli", value_kind="marker-shaped"):
                        common = [sys.executable, str(MODULE_PATH), "--root", tmpdir,
                                  "--thread-id", value, "--parent-thread-id", value, "--session-sid", value,
                                  "--stats-script", str(Path(tmpdir) / "absent.py")]
                        machine = subprocess.run(common + ["--format", "json"], capture_output=True, text=True)
                        self.assertEqual(machine.returncode, 0, "private machine readback must succeed")
                        payload = json.loads(machine.stdout)
                        self.assertTrue(all(payload[key] == value for key in ("thread_id", "parent_thread_id", "session_sid")))
                        public = subprocess.run(common + ["--format", "markdown", "--section", "plan"],
                                                capture_output=True, text=True)
                        self.assertEqual(public.returncode, 0, "public writer must succeed")
                        self.assertTrue(value not in public.stdout + public.stderr,
                                        "marker-shaped present identity must be masked by CLI")
                for section in ("plan", "code-draft", "packet"):
                    with self.subTest(section=section, value_kind="uuid" if "-" in value else "opaque"):
                        rendered = MODULE.render_markdown(context, section=section)
                        expected = fields if section != "packet" else [fields[0], fields[2]]
                        self.assertEqual(re.findall(r"(?m)^- (Thread ID|Parent thread ID|Session SID):", rendered), expected)
                        self.assertTrue(value not in rendered, "tracked Markdown must mask present identity")
                        for field in expected:
                            self.assertIn(f"- {field}: `<REDACTED>`", rendered)
                        self.assertIn("- Captured from: `manual-owner`", rendered)
                        self.assertIn("- Captured at: `2026-11-15T01:00:00Z`", rendered)

    def test_markdown_preserves_na_metadata_and_redacted_idempotence(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.dict(os.environ, {}, clear=True):
            context = MODULE.collect_context(MODULE.parse_args([
                "--root", tmpdir, "--captured-at", "2026-11-15T01:00:00Z",
            ]))
        for section in ("plan", "code-draft", "packet"):
            text = MODULE.render_markdown(context, section=section)
            self.assertIn(f"- Thread ID: `{context.thread_id}`", text)
            self.assertIn(f"- Session SID: `{context.session_sid}`", text)
            self.assertTrue(context.thread_id.startswith("N/A (why="))
            if section != "packet":
                self.assertIn(f"- Parent thread ID: `{context.parent_thread_id}`", text)
            safe = replace(context, thread_id="<REDACTED>", parent_thread_id="<REDACTED>", session_sid="<REDACTED>")
            rendered = MODULE.render_markdown(safe, section=section)
            self.assertEqual(rendered, MODULE.render_markdown(safe, section=section))
            for label, value in (("Relation", context.relation), ("Launch surface", context.launch_surface),
                                 ("Captured from", context.captured_from), ("Captured at", context.captured_at)):
                self.assertIn(f"- {label}: `{value}`", rendered)
        for role in ("architect", "planner", "coder", "reviewer", "manager"):
            with tempfile.TemporaryDirectory() as tmpdir, mock.patch.dict(os.environ, {}, clear=True):
                missing = MODULE.collect_context(MODULE.parse_args(["--root", tmpdir, "--session-key", role]))
                reason = f"N/A (why=.planveyor.session.{role} is missing or empty)"
                self.assertEqual(missing.session_sid, reason)
                for section in ("plan", "code-draft", "packet"):
                    self.assertIn(f"- Session SID: `{reason}`", MODULE.render_markdown(missing, section=section))

        empty = {
            "thread_id": "N/A (why=CODEX_THREAD_ID and wrapper receipts did not expose a live thread id)",
            "parent_thread_id": "N/A (why=not exposed by env, wrapper receipts, or session stats)",
            "session_sid": "N/A (why=session key was not provided and ROLE env is empty)",
        }
        self.assertTrue(all(getattr(context, key) == value for key, value in empty.items()),
                        "empty-key context must preserve exact missing reasons")
        custom_key = "_".join(("synthetic", "custom", "missing"))
        self.assertTrue(custom_key not in ("architect", "planner", "coder", "reviewer", "manager"),
                        "custom fixture must use a noncanonical session key")
        for session_key in ("", custom_key):
            with self.subTest(key_kind="custom" if session_key else "empty"):
                with tempfile.TemporaryDirectory() as tmpdir, mock.patch.dict(os.environ, {}, clear=True):
                    root = Path(tmpdir)
                    stats = root / "absent_stats.py"
                    self.assertTrue(not stats.exists() and not (root / (".planveyor.session." + session_key)).exists(),
                                    "missing-value fixture must have no stats source or session pointer")
                    args = ["--root", str(root), "--session-key", session_key,
                            "--stats-script", str(stats), "--captured-at", "2026-11-15T01:00:00Z"]
                    observed = MODULE.collect_context(MODULE.parse_args(args))
                    identities = dict(empty)
                    if session_key:
                        identities["session_sid"] = "N/A (why=.planveyor.session." + session_key + " is missing or empty)"
                    expected = {
                        "relation": observed.relation,
                        **identities,
                        "launch_surface": observed.launch_surface,
                        "captured_from": observed.captured_from,
                        "captured_at": "2026-11-15T01:00:00Z",
                    }
                    self.assertTrue(MODULE.asdict(observed) == {**expected, "authority_context": None},
                                    "private context must retain exact legacy fields and missing reasons")
                    private_kv = dict(line.split("=", 1) for line in MODULE.render_kv(observed).splitlines())
                    self.assertTrue(private_kv == expected, "private KV must retain exact missing reasons")
                    common = [sys.executable, str(MODULE_PATH.resolve()), *args]
                    for output_format in ("json", "kv"):
                        machine = subprocess.run(common + ["--format", output_format], cwd=REPO_ROOT,
                                                 capture_output=True, text=True)
                        self.assertTrue(machine.returncode == 0 and not machine.stderr,
                                        "machine missing-value readback must succeed without diagnostics")
                        payload = (json.loads(machine.stdout) if output_format == "json" else
                                   dict(line.split("=", 1) for line in machine.stdout.splitlines()))
                        self.assertTrue(payload == expected,
                                        "machine CLI must retain seven legacy fields and exact missing reasons")
                    metadata = {
                        "Relation": observed.relation,
                        "Launch surface": observed.launch_surface,
                        "Captured from": observed.captured_from,
                        "Captured at": observed.captured_at,
                    }
                    for section in ("plan", "code-draft", "packet"):
                        public = subprocess.run(common + ["--format", "markdown", "--section", section],
                                                cwd=REPO_ROOT, capture_output=True, text=True)
                        self.assertTrue(public.returncode == 0 and not public.stderr,
                                        "public missing-value readback must succeed without diagnostics")
                        fields = [("Thread ID", empty["thread_id"])]
                        if section != "packet":
                            fields.append(("Parent thread ID", empty["parent_thread_id"]))
                        fields.append(("Session SID", "<REDACTED>" if session_key else empty["session_sid"]))
                        for rendered in (MODULE.render_markdown(observed, section=section), public.stdout):
                            actual = re.findall(r"(?m)^- (Thread ID|Parent thread ID|Session SID): `([^`\n]*)`$",
                                                rendered)
                            self.assertTrue(actual == fields,
                                            "public missing fields must preserve exact values and section cardinality")
                            actual_metadata = dict(re.findall(
                                r"(?m)^- (Relation|Launch surface|Captured from|Captured at): `([^`\n]*)`$", rendered))
                            self.assertTrue(actual_metadata == metadata,
                                            "public missing-value rendering must preserve controlled metadata")
                            if session_key:
                                self.assertTrue(identities["session_sid"] not in rendered,
                                                "public custom-key SID must not expose its private missing reason")

    def test_markdown_masks_session_stats_parent_without_changing_machine_identity(self) -> None:
        value = "-".join(("f" * 8, "e" * 4, "4" + "d" * 3, "8" + "c" * 3, "b" * 12))
        parent = ":".join(("synthetic", "stats", "parent"))
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.dict(os.environ, {}, clear=True):
            root = Path(tmpdir)
            stats = self._fake_stats_script(root, f"parent_thread_id={parent}\noriginator=codex_exec\nsource=exec\n")
            context = MODULE.collect_context(MODULE.parse_args([
                "--root", tmpdir, "--thread-id", value, "--session-sid", value,
                "--stats-script", str(stats), "--captured-at", "2026-11-15T01:00:00Z",
            ]))
        self.assertTrue(context.parent_thread_id == parent)
        self.assertTrue(context.thread_id == context.session_sid == value)
        self.assertTrue(f"parent_thread_id={parent}" in MODULE.render_kv(context))
        self.assertTrue(MODULE.asdict(context)["parent_thread_id"] == parent)
        markdown = MODULE.render_markdown(context, section="plan")
        self.assertTrue(value not in markdown and parent not in markdown, "stats identity must be masked")
        self.assertIn("- Parent thread ID: `<REDACTED>`", markdown)

    def test_wrapper_surface_shells_into_python_helper(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _write_file(root / ".planveyor.session.coder", "# session\nsid-999\n")
            stats_script = self._fake_stats_script(
                root,
                "parent_thread_id=\noriginator=codex_exec\nsource=exec\n",
            )
            fixture_env = {
                "PLANVEYOR_ROOT": str(REPO_ROOT),
                "ROLE": "Coder",
                "CODEX_THREAD_ID": "thread-wrapper",
            }
            command = dedent(
                f"""\
                source "{REPO_ROOT}/scripts/planveyor.zsh"
                planveyor_plan_provenance_context \
                  --root "{root}" \
                  --stats-script "{stats_script}" \
                  --captured-at "2026-03-30T03:30:00Z" \
                  --format kv
                """
            )
            result = run_zsh_fixture(
                command,
                cwd=root,
                path=os.environ.get("PATH", os.defpath),
                pybin=sys.executable,
                fixture_env=fixture_env,
                capture_output=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("thread_id=thread-wrapper", result.stdout)
        self.assertIn("session_sid=sid-999", result.stdout)
        self.assertIn("captured_from=env", result.stdout)

    def test_json_output_is_machine_readable(self) -> None:
        args = MODULE.parse_args(
            [
                "--thread-id",
                "thread-json",
                "--session-sid",
                "sid-json",
                "--launch-surface",
                "codex-cli",
                "--captured-from",
                "manual-owner",
                "--captured-at",
                "2026-03-30T03:40:00Z",
                "--format",
                "json",
            ]
        )
        context = MODULE.collect_context(args)
        payload = json.loads(json.dumps(MODULE.asdict(context), ensure_ascii=False))

        self.assertEqual(payload["thread_id"], "thread-json")
        self.assertEqual(payload["session_sid"], "sid-json")
        self.assertEqual(payload["captured_from"], "manual-owner")


class ProvenanceFacadeProjectRootTests(unittest.TestCase):
    """The public entrypoint stamps from the selected project, not the runtime."""

    def _run_public(
        self,
        entry: Path,
        project: Path,
        environment: dict[str, str],
        *arguments: str,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(entry), "--project", str(project), *arguments],
            cwd=project,
            env=environment,
            stdin=subprocess.DEVNULL,
            text=True,
            capture_output=True,
            check=False,
            timeout=120,
        )

    def test_public_stamp_reads_session_pointer_from_project_root(self) -> None:
        with AuthorityFixture(identity="planveyor") as fixture:
            entry = write(
                fixture.runtime_root,
                "bin/planveyor",
                (REPO_ROOT / "bin" / "planveyor").read_bytes(),
                executable=True,
            )
            commit_all(fixture.runtime_root, "public provenance facade")
            target = fixture.target_root
            plan_rel = "docs/plans/260929_1200_provenance_fixture.md"
            write(target, plan_rel, "# Plan: provenance fixture\n")
            commit_all(target, "provenance plan fixture")
            write(target, ".planveyor.session.architect", "# fixture\ntarget-sid-architect\n")
            environment = fixture.environment()
            state_root = fixture.root / "state"
            state_root.mkdir()
            environment["PLANVEYOR_STATE_ROOT"] = str(state_root)
            stamp_arguments = (
                "planveyor_plan_provenance_stamp",
                plan_rel,
                "--session-key",
                "architect",
                "--captured-at",
                "2026-09-29T09:00:00Z",
            )

            target_only = self._run_public(entry, target, environment, *stamp_arguments)
            machine_before = self._run_public(entry, target, environment,
                "planveyor_plan_provenance_context", "--session-key", "architect", "--format", "json")

            # A same-named pointer inside the runtime checkout must not leak
            # into the consumer's provenance, while an explicit --root still
            # selects the caller's own root.
            write(fixture.runtime_root, ".planveyor.session.architect", "# decoy\nruntime-sid-decoy\n")
            commit_all(fixture.runtime_root, "runtime decoy session pointer")
            with_decoy = self._run_public(entry, target, environment, *stamp_arguments)
            machine_after = self._run_public(entry, target, environment,
                "planveyor_plan_provenance_context", "--session-key", "architect", "--format", "json")
            explicit_root = self._run_public(
                entry,
                target,
                environment,
                "planveyor_plan_provenance_context",
                "--root",
                str(fixture.runtime_root),
                "--session-key",
                "architect",
                "--captured-at",
                "2026-09-29T09:00:00Z",
                "--format",
                "kv",
            )

        for result in (target_only, with_decoy, explicit_root):
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for result in (machine_before, machine_after):
            self.assertEqual(result.returncode, 0, "machine source readback must succeed")
            self.assertTrue(json.loads(result.stdout)["session_sid"] == "target-sid-architect")
        self.assertIn("- Session SID: `<REDACTED>`", target_only.stdout)
        self.assertIn("- Session SID: `<REDACTED>`", with_decoy.stdout)
        self.assertNotIn("runtime-sid-decoy", with_decoy.stdout)
        self.assertIn("session_sid=runtime-sid-decoy", explicit_root.stdout)

    def test_public_facade_passes_only_a_set_caller_thread_id(self) -> None:
        with AuthorityFixture(identity="planveyor") as fixture:
            entry = write(
                fixture.runtime_root,
                "bin/planveyor",
                (REPO_ROOT / "bin" / "planveyor").read_bytes(),
                executable=True,
            )
            commit_all(fixture.runtime_root, "public provenance facade")
            target = fixture.target_root
            plan_rel = "docs/plans/260929_1200_thread_fixture.md"
            write(target, plan_rel, "# Plan: thread fixture\n")
            commit_all(target, "thread plan fixture")
            environment = fixture.environment()
            state_root = fixture.root / "state"
            state_root.mkdir()
            environment["PLANVEYOR_STATE_ROOT"] = str(state_root)
            stamp_arguments = (
                "planveyor_plan_provenance_stamp",
                plan_rel,
                "--captured-at",
                "2026-09-29T09:00:00Z",
            )

            without_thread = self._run_public(entry, target, environment, *stamp_arguments)
            empty_thread = self._run_public(
                entry, target, {**environment, "CODEX_THREAD_ID": ""}, *stamp_arguments
            )
            with_thread = self._run_public(
                entry,
                target,
                {
                    **environment,
                    "CODEX_THREAD_ID": "thread-facade-caller",
                    "CODEX_PARENT_THREAD_ID": "parent-not-forwarded",
                },
                *stamp_arguments,
            )
            for caller in (None, "", "thread-facade-caller"):
                caller_env = dict(environment)
                caller_env.pop("CODEX_THREAD_ID", None)
                if caller is not None:
                    caller_env["CODEX_THREAD_ID"] = caller
                caller_env["CODEX_PARENT_THREAD_ID"] = "parent-not-forwarded"
                machine = self._run_public(entry, target, caller_env,
                    "planveyor_plan_provenance_context", "--format", "json")
                self.assertEqual(machine.returncode, 0, "caller machine readback must succeed")
                data = json.loads(machine.stdout)
                if caller:
                    self.assertTrue(data["thread_id"] == caller)
                    self.assertEqual(data["captured_from"], "env")
                else:
                    self.assertTrue(data["thread_id"].startswith("N/A (why=CODEX_THREAD_ID"))
                self.assertTrue(data["parent_thread_id"].startswith("N/A (why="))

        for result in (without_thread, empty_thread, with_thread):
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("- Thread ID: `<REDACTED>`", with_thread.stdout)
        self.assertIn("- Captured from: `env`", with_thread.stdout)
        self.assertNotIn("parent-not-forwarded", with_thread.stdout)
        for result in (without_thread, empty_thread):
            self.assertIn("- Thread ID: `N/A (why=CODEX_THREAD_ID", result.stdout)
            self.assertNotIn("thread-facade-caller", result.stdout)


if __name__ == "__main__":
    unittest.main()
