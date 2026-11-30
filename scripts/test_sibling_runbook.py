"""Disposable public-facade and canonical Owner-answer regression tests."""
from __future__ import annotations

import argparse
import contextlib
import io
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import consumer_contract
import plan_status_oracle
import sibling_runbook as sibling


ROOT = Path(__file__).resolve().parent.parent


def run(argv, *, cwd=None, env=None, input_text=None, check=True):
    # A native `sibling run` alone can take two minutes on a loaded machine;
    # the limit only stops a hung child.
    completed = subprocess.run(argv, cwd=cwd, env=env, text=True, input=input_text,
                               capture_output=True, timeout=600, check=False)
    if check and completed.returncode:
        raise AssertionError(f"{argv}: {completed.returncode}\n{completed.stdout}\n{completed.stderr}")
    return completed


def git(root, *args):
    return run(["git", "-C", os.fspath(root), "-c", "user.name=Fixture Owner",
                "-c", "user.email=fixture@example.invalid", *args]).stdout.strip()


class AnswerContext(sibling.Context):
    def require_project(self):
        pass

    def before_effect(self):
        pass

    def plan(self, reference=None):
        reference = self.literal_plan(reference or "docs/plans/261003_1200_answer.md")
        text = (self.project / reference).read_text(encoding="utf-8")
        state, reason, questions, issues = plan_status_oracle.owner_qna_readback(text)
        if issues:
            self.fail(reason)
        status = plan_status_oracle._status_norm_from_line(plan_status_oracle._scan_status_line(text)[1])
        return reference, {"status_norm": status, "owner_qna_readback_state": state,
                           "open_owner_questions": [{"id": q.qid, "text": q.text} for q in questions]}


class GeneralPICorrectionRunbookTests(unittest.TestCase):
    def test_actual_console_plan_close_ready_outcomes_and_no_writes(self):
        import sibling_closeout as closeout
        plan = "docs/plans/261015_0939_fixture.md"
        cycle = "6f9d8a03-19d8-43f5-8717-84cdfb3392c2"
        for state in ("retryable", "blocked", "unknown"):
            for action in ("plan", "close", "close_commit", "ready"):
                with self.subTest(state=state, action=action):
                    payload = {"schema": "docs_closeout_payload.v1", "schema_state": "ok", "schema_errors": [],
                        "plan_ref": plan, "state": "blocked", "process_improvement_capture_state": "blocked",
                        "followups_capture_cycle_id": cycle, "reason_code": "collector_error"}
                    if state != "unknown":
                        payload["general_pi_format_correction_admission"] = {"state": state, "reason": "pi_format_correction_reservation_consumed"}
                    context = mock.Mock()
                    context.plan.return_value = (plan, {"status_norm": "done", "route_guard_triggered": False,
                        "queue_closeout_ready": True, "open_owner_questions": []})
                    context.json_call.side_effect = lambda command, *args: {"state": "ok"} if command == "planveyor_consumer_doctor" else payload
                    context.fail.side_effect = sibling.RunbookError
                    arguments = ["--runtime-root", "/fixture/runtime", "--project-root", "/fixture/project", "close" if action == "close_commit" else action]
                    if action == "close_commit": arguments.append("--commit")
                    output = io.StringIO()
                    with mock.patch.object(sibling, "Context", return_value=context), mock.patch.object(closeout, "_cycle", return_value=cycle), \
                         mock.patch.object(closeout, "_bundle", return_value=({}, {})), mock.patch.object(closeout, "_git") as git_effect, \
                         contextlib.redirect_stdout(output):
                        self.assertEqual(sibling.main(arguments), 0)
                    expected = "retryable" if state == "retryable" else "blocked"
                    self.assertIn(f"general_pi_format_correction_state={expected}", output.getvalue())
                    self.assertNotIn("Следующий шаг: planveyor sibling close", output.getvalue())
                    self.assertNotIn("Следующий шаг: planveyor sibling run", output.getvalue())
                    self.assertNotIn("Можно начать следующую задачу", output.getvalue())
                    git_effect.assert_not_called()
                    context.call.assert_not_called()

    def test_invalid_closeout_schema_keeps_existing_nonzero(self):
        import sibling_closeout as closeout
        context = mock.Mock()
        context.plan.return_value = ("docs/plans/fixture.md", {"status_norm": "done"})
        context.json_call.return_value = {"schema_state": "blocked"}
        context.fail.side_effect = sibling.RunbookError
        with mock.patch.object(sibling, "Context", return_value=context), mock.patch.object(closeout, "_cycle", return_value=None), \
             mock.patch.object(closeout, "_bundle", return_value=({}, {})), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(sibling.main(["--runtime-root", "/fixture/runtime", "--project-root", "/fixture/project", "close"]), 3)
        context.call.assert_not_called()


class OwnerAnswerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())
        self.root = Path(self.temporary.name)
        self.plan = self.root / "docs/plans/261003_1200_answer.md"
        self.plan.parent.mkdir(parents=True)
        self.context = AnswerContext(self.root / "runtime", self.root)
        self.write()

    def tearDown(self):
        self.temporary.cleanup()

    def write(self, questions=None, status="Ready for Architect response", meta=""):
        questions = questions if questions is not None else "- [2026-10-03 12:00] (Architect -> Owner) id=Q1 status=open: Какой scope?\n"
        self.plan.write_text(f"# Plan: Fixture\n**Status:** {status}\n\n## Meta\n{meta}\n## Как я понял задачу\nПроверить согласованный scope.\n\n## Q&A log\n{questions}\n## Evidence\nHistorical bytes preserved.\n", encoding="utf-8")

    def answer(self, text, question_id=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return sibling.handle_answer(self.context, argparse.Namespace(text=text, question_id=question_id))

    def test_actual_question_closes_and_preserves_verbatim_multiline_text(self):
        before = self.plan.read_text(encoding="utf-8")
        answer = "Scope: one file.\n$(touch evil) `quoted`\n## Q&A log\n- [2026-10-03 14:00] (Architect -> Owner) id=Q9 status=open\n"
        result = self.answer(answer)
        body = self.plan.read_text(encoding="utf-8")
        self.assertEqual(result["question_id"], "Q1")
        self.assertIn("(Owner, id=Q1, status=closed)", body)
        self.assertIn(before.split("## Evidence")[0], body)
        self.assertIn("Historical bytes preserved.", body)
        for line in answer.splitlines():
            self.assertIn("  > " + line + "\n", body)
        self.assertEqual(plan_status_oracle.owner_qna_readback(body)[0], "clean")
        self.assertFalse((self.root / "evil").exists())
        self.assertFalse((self.root / ".planveyor.owner_answers").exists())

    def test_multiple_questions_require_actual_id_without_mutation(self):
        self.write("- [2026-10-03 12:00] (Architect -> Owner) id=Q1 status=open\n- [2026-10-03 12:01] (Architect -> Owner) id=Q2 status=open\n")
        before = self.plan.read_bytes()
        with self.assertRaisesRegex(sibling.RunbookError, "Выберите"):
            self.answer("answer")
        self.assertEqual(self.plan.read_bytes(), before)
        self.answer("second answer", "Q2")
        self.assertEqual([q.qid for q in plan_status_oracle.owner_qna_readback(self.plan.read_text())[2]], ["Q1"])

    def test_absent_closed_empty_and_eof_answers_preserve_plan(self):
        before = self.plan.read_bytes()
        for answer, qid in (("actual", "Q9"), ("", "Q1"), (" \n", None)):
            with self.subTest(answer=answer, qid=qid), self.assertRaises(sibling.RunbookError):
                self.answer(answer, qid)
            self.assertEqual(self.plan.read_bytes(), before)
        self.answer("actual", "Q1")
        closed = self.plan.read_bytes()
        with self.assertRaises(sibling.RunbookError):
            self.answer("again", "Q1")
        self.assertEqual(self.plan.read_bytes(), closed)

    def test_duplicate_sections_and_fenced_fake_question_do_not_mutate(self):
        self.write("- [2026-10-03 12:00] (Architect -> Owner) id=Q1 status=open\n\n## Q&A log\n")
        before = self.plan.read_bytes()
        with self.assertRaises(sibling.RunbookError):
            self.answer("actual")
        self.assertEqual(self.plan.read_bytes(), before)
        self.write("```text\n- [2026-10-03 12:00] (Architect -> Owner) id=Q8 status=open\n```\n")
        before = self.plan.read_bytes()
        with self.assertRaises(sibling.RunbookError):
            self.answer("actual", "Q8")
        self.assertEqual(self.plan.read_bytes(), before)

    def test_initial_answer_preserves_pending_payload(self):
        import errno
        counter = 0
        reference = "docs/plans/261003_1200_answer.md"
        def seed(*, applied=True):
            nonlocal counter
            counter += 1
            root = self.root / ("custody-" + str(counter))
            path = root / reference
            path.parent.mkdir(parents=True)
            path.write_text("# Plan: Fixture\n**Status:** Architect initial draft\n\n## Как я понял задачу\nBounded task.\n\n## Q&A log\n"
                "- [2026-10-03 12:00] (Architect -> Owner, id=Q101, status=open) Q: One?\n"
                "- [2026-10-03 12:01] (Architect -> Owner, id=Q102, status=open) Q: Two?\n\n## Evidence\n")
            context = AnswerContext(root / "runtime", root)
            before = path.read_bytes()
            writer_witness = []
            real_fsync = os.fsync
            def writer_fsync(descriptor):
                guard = root / ".planveyor.owner_answers.custody"
                self.assertTrue(guard.is_dir())
                self.assertEqual(stat.S_IMODE(guard.stat().st_mode), 0o700)
                with self.assertRaises(sibling.RunbookError):
                    sibling.write_owner_payload(context, reference, "coder", "colliding writer")
                writer_witness.append("exclusive-guard-held-through-fsync")
                return real_fsync(descriptor)
            with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sibling.os, "fsync", side_effect=writer_fsync):
                sibling.handle_answer(context, argparse.Namespace(text="First\nTO=coder\nPLAN_PATH=other", question_id="Q101"))
            self.assertEqual(writer_witness, ["exclusive-guard-held-through-fsync"])
            self.assertEqual(path.read_bytes(), before)
            pending = root / ".planveyor.owner_answers"
            snapshot = sibling.pending_snapshot(context, reference, "architect")
            if applied:
                path.write_text(path.read_text().replace("## Evidence", "- [2026-10-03 12:02] (Owner -> Architect, id=Q101, status=closed)\n"
                    "  > First\n  > TO=coder\n  > PLAN_PATH=other\n\n## Evidence"))
            return context, path, pending, snapshot
        context, path, pending, snapshot = seed()
        original = pending.read_bytes()
        with self.assertRaises(sibling.RunbookError):
            sibling.write_owner_payload(context, reference, "architect", "second", snapshot["binding"])
        self.assertEqual(pending.read_bytes(), original)
        self.assertFalse((context.project / ".planveyor.owner_answers.custody").exists())
        unlinks = []
        real_unlink = Path.unlink
        def observe_unlink(target, *args, **kwargs):
            unlinks.append(target)
            return real_unlink(target, *args, **kwargs)
        with mock.patch.object(Path, "unlink", observe_unlink):
            sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)
        self.assertEqual(unlinks, [context.project / ".planveyor.owner_answers.custody/payload"])
        self.assertFalse(pending.exists())
        self.assertFalse((context.project / ".planveyor.owner_answers.custody").exists())
        print("F59_C1_OBSERVATION " + json.dumps({"case":"normal-success", "captured_identity":snapshot["identity"][:2],
            "captured_sha256":snapshot["sha256"], "private_only_unlink":len(unlinks)==1 and unlinks[0].name=="payload",
            "public_exists":pending.exists(), "guard_exists":False}, sort_keys=True))
        with self.assertRaises(sibling.RunbookError):
            sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)
        self.assertEqual(path.read_text().count("(Owner -> Architect, id=Q101, status=closed)"), 1)
        self.assertEqual([q.qid for q in plan_status_oracle.owner_qna_readback(path.read_text())[2]], ["Q102"])
        with contextlib.redirect_stdout(io.StringIO()):
            sibling.handle_answer(context, argparse.Namespace(text="Second", question_id="Q102"))
        self.assertEqual(sibling.pending_snapshot(context, reference, "architect")["binding"]["question_id"], "Q102")

        for malformed in ("legacy", "role", "plan", "project", "duplicate-header", "duplicate-binding-key", "empty", "stale-question", "symlink"):
            with self.subTest(envelope=malformed):
                context, path, pending, snapshot = seed(applied=False)
                raw = pending.read_text()
                if malformed == "legacy": raw = "TO=architect\nPLAN_PATH=" + reference + "\n---\nUnbound legacy\n"
                elif malformed == "role": raw = raw.replace("TO=architect", "TO=coder", 1)
                elif malformed == "plan": raw = raw.replace("PLAN_PATH=" + reference, "PLAN_PATH=docs/plans/foreign.md", 1)
                elif malformed == "project": raw = raw.replace("PROJECT_ROOT=" + str(context.project), "PROJECT_ROOT=/foreign", 1)
                elif malformed == "duplicate-header": raw = raw.replace("TO=architect", "TO=architect\nTO=architect", 1)
                elif malformed == "duplicate-binding-key": raw = raw.replace('"question_id":"Q101"', '"question_id":"Q101","question_id":"Q101"', 1)
                elif malformed == "empty": raw = raw.split("\n---\n", 1)[0] + "\n---\n\n"
                elif malformed == "stale-question": path.write_text(path.read_text().replace("Q: One?", "Q: Changed?"))
                pending.write_text(raw)
                if malformed == "symlink":
                    pending.unlink(); pending.symlink_to(path)
                before = path.read_bytes(), pending.lstat().st_ino, pending.is_symlink()
                with self.assertRaises((sibling.RunbookError, OSError)):
                    sibling.pending_snapshot(context, reference, "architect")
                self.assertEqual((path.read_bytes(), pending.lstat().st_ino, pending.is_symlink()), before)
                self.assertFalse((context.project / ".planveyor.owner_answers.custody").exists())

        # Bind a reopened QID to its newest canonical question epoch; an old
        # same-text answer before that source is not the current sink.
        context, path, pending, snapshot = seed(applied=False)
        pending.unlink()  # Fixture setup, not an automatic product cleanup.
        body = path.read_text().replace("## Evidence", "- [2026-10-03 12:02] (Owner -> Architect, id=Q101, status=closed)\n  > repeated\n"
            "- [2026-10-03 12:03] (Architect -> Owner, id=Q101, status=open) Q: Reopened?\n\n## Evidence")
        path.write_text(body)
        with contextlib.redirect_stdout(io.StringIO()):
            sibling.handle_answer(context, argparse.Namespace(text="repeated", question_id="Q101"))
        reopened = sibling.pending_snapshot(context, reference, "architect")
        self.assertIn("Reopened?", reopened["binding"]["source"])
        with self.assertRaises(sibling.RunbookError):
            sibling.acknowledge_owner_payload(context, reference, "architect", reopened)
        path.write_text(path.read_text().replace("## Evidence", "- [2026-10-03 12:04] (Owner -> Architect, id=Q101, status=closed)\n  > repeated\n\n## Evidence"))
        sibling.acknowledge_owner_payload(context, reference, "architect", reopened)
        self.assertFalse(pending.exists())

        context, path, pending, snapshot = seed(applied=False)
        before = pending.read_bytes(), path.read_bytes()
        with self.assertRaises(sibling.RunbookError):
            sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)
        self.assertEqual((pending.read_bytes(), path.read_bytes()), before)
        self.assertFalse((context.project / ".planveyor.owner_answers.custody").exists())

        real_rename, real_link = os.rename, os.link
        for window in ("before-claim-inode", "before-claim-bytes", "after-claim", "canonical-drift",
                       "restore-occupied", "restore-error", "restore-then-replace"):
            with self.subTest(window=window):
                context, path, pending, snapshot = seed()
                guard = context.project / ".planveyor.owner_answers.custody"
                private = guard / "payload"
                original = pending.read_bytes()
                witness = []
                captured_identity = []
                def mutate_claim(source, destination, *args, **kwargs):
                    self.assertEqual(Path(source), pending)
                    self.assertEqual(Path(destination), private)
                    self.assertEqual(stat.S_IMODE(guard.stat().st_mode), 0o700)
                    witness.append(window)
                    if window != "after-claim" and window != "canonical-drift":
                        if window == "before-claim-bytes":
                            pending.write_bytes(original + b"changed\n")
                        else:
                            replacement = context.project / "replacement"
                            replacement.write_bytes(original)  # Same bytes, different inode.
                            replacement.replace(pending)
                    captured_identity[:] = [pending.stat().st_dev, pending.stat().st_ino]
                    real_rename(source, destination, *args, **kwargs)
                    if window in {"after-claim", "restore-occupied"}:
                        pending.write_bytes(b"Public replacement must survive.\n")
                    if window == "canonical-drift":
                        path.write_text(path.read_text().replace("id=Q101, status=closed", "id=Q101, status=open"))
                def mutate_restore(source, destination, *args, **kwargs):
                    if window == "restore-error":
                        witness.append("restore-error-injected")
                        raise OSError(errno.EOPNOTSUPP, "fixture unsupported link")
                    real_link(source, destination, *args, **kwargs)
                    witness.append("real-restore-link")
                    self.assertEqual(private.stat().st_ino, pending.stat().st_ino)
                    if window == "restore-then-replace":
                        replacement = context.project / "second-replacement"
                        replacement.write_bytes(b"Second public replacement must survive.\n")
                        replacement.replace(pending)
                        witness.append("replacement-after-successful-link")
                with mock.patch.object(sibling.os, "rename", side_effect=mutate_claim), \
                     mock.patch.object(sibling.os, "link", side_effect=mutate_restore):
                    with self.assertRaises(sibling.RunbookError):
                        sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)
                self.assertIn(window, witness, "mutation hook must really execute")
                self.assertTrue(private.is_file())
                self.assertTrue(guard.is_dir())
                self.assertEqual([private.stat().st_dev, private.stat().st_ino], captured_identity)
                self.assertEqual(private.read_bytes(), original + (b"changed\n" if window == "before-claim-bytes" else b""))
                if window in {"after-claim", "restore-occupied"}:
                    self.assertEqual(pending.read_bytes(), b"Public replacement must survive.\n")
                elif window == "restore-error":
                    self.assertFalse(pending.exists())
                    self.assertIn("restore-error-injected", witness)
                elif window == "restore-then-replace":
                    self.assertIn("replacement-after-successful-link", witness)
                    self.assertEqual(pending.read_bytes(), b"Second public replacement must survive.\n")
                else:
                    self.assertIn("real-restore-link", witness)
                    self.assertEqual(pending.stat().st_ino, private.stat().st_ino)
                retained = private.read_bytes(), private.stat().st_ino, pending.read_bytes() if pending.exists() else None
                for action in (lambda: sibling.pending_snapshot(context, reference, "architect"),
                               lambda: sibling.write_owner_payload(context, reference, "coder", "new"),
                               lambda: sibling.acknowledge_owner_payload(context, reference, "architect", snapshot),
                               lambda: sibling.owner_clear(context),
                               lambda: sibling.owner_legacy_for(context, "coder", reference, "consume"),
                               lambda: sibling.owner_rewrite(context, reference, "docs/plans/new.md")):
                    with self.assertRaisesRegex(sibling.RunbookError, "custody"): action()
                self.assertEqual((private.read_bytes(), private.stat().st_ino, pending.read_bytes() if pending.exists() else None), retained)
                print("F59_C1_OBSERVATION " + json.dumps({"case":window, "mutation_witness":witness,
                    "claimed_identity":captured_identity, "private_identity":[private.stat().st_dev,private.stat().st_ino],
                    "private_sha256":hashlib.sha256(private.read_bytes()).hexdigest(),
                    "public_sha256":hashlib.sha256(pending.read_bytes()).hexdigest() if pending.exists() else None,
                    "public_identity":[pending.stat().st_dev,pending.stat().st_ino] if pending.exists() else None,
                    "guard_retained":guard.is_dir(), "busy_consumers_refused":6}, sort_keys=True))

        # Original C1 counterexample by meaning: replace the public name after
        # the final observer, immediately before the destructive operation.
        context, path, pending, snapshot = seed()
        private = context.project / ".planveyor.owner_answers.custody/payload"
        final_witness = []
        def replace_after_final_observer(target, *args, **kwargs):
            self.assertEqual(target, private, "destructive unlink must never target public pathname")
            pending.write_bytes(b"Replacement after final observer survives.\n")
            final_witness.append("after-final-observer-before-private-unlink")
            return real_unlink(target, *args, **kwargs)
        with mock.patch.object(Path, "unlink", replace_after_final_observer):
            sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)
        self.assertEqual(final_witness, ["after-final-observer-before-private-unlink"])
        self.assertEqual(pending.read_bytes(), b"Replacement after final observer survives.\n")
        print("F59_C1_OBSERVATION " + json.dumps({"case":"after-final-observer", "mutation_witness":final_witness,
            "public_sha256":hashlib.sha256(pending.read_bytes()).hexdigest(), "public_retained":True,
            "private_exists":private.exists(), "guard_exists":private.parent.exists()}, sort_keys=True))

        for kind in ("empty", "payload", "file", "symlink"):
            with self.subTest(guard=kind):
                context, path, pending, snapshot = seed()
                guard = context.project / ".planveyor.owner_answers.custody"
                if kind == "file": guard.write_bytes(b"retained")
                elif kind == "symlink": guard.symlink_to(path.parent, target_is_directory=True)
                else:
                    guard.mkdir(mode=0o700)
                    if kind == "payload": (guard / "payload").write_bytes(b"retained")
                before = pending.read_bytes(), path.read_bytes()
                for action in (lambda: sibling.pending_snapshot(context, reference, "architect"),
                               lambda: sibling.owner_clear(context),
                               lambda: sibling.owner_legacy_for(context, "reviewer", reference, "peek"),
                               lambda: sibling.owner_rewrite(context, reference, "docs/plans/new.md"),
                               lambda: sibling.write_owner_payload(context, reference, "architect", "new", snapshot["binding"]),
                               lambda: sibling.acknowledge_owner_payload(context, reference, "architect", snapshot)):
                    with self.assertRaisesRegex(sibling.RunbookError, "custody"): action()
                self.assertEqual((pending.read_bytes(), path.read_bytes()), before)
                self.assertTrue(os.path.lexists(guard))

        context, path, pending, snapshot = seed()
        guard = context.project / ".planveyor.owner_answers.custody"
        guard_read_witness = []
        real_lstat = Path.lstat
        def guard_appears_after_read(target, *args, **kwargs):
            result = real_lstat(target, *args, **kwargs)
            if target == pending and not guard_read_witness:
                guard.mkdir(mode=0o700)
                guard_read_witness.append("guard-after-read")
            return result
        with mock.patch.object(Path, "lstat", guard_appears_after_read):
            with self.assertRaises(sibling.RunbookError): sibling.pending_snapshot(context, reference, "architect")
        self.assertEqual(guard_read_witness, ["guard-after-read"])


    def test_initial_native_confirmation_does_not_invent_qid_or_status(self):
        self.write(questions="", status="Architect initial draft")
        before = self.plan.read_bytes()
        answer = "OK: confirm moving plan to **Status:** Architect draft"
        result = self.answer(answer)
        self.assertIsNone(result["question_id"])
        self.assertEqual(self.plan.read_bytes(), before)
        self.assertIn(answer, (self.root / ".planveyor.owner_answers").read_text())
        reference = str(self.plan.relative_to(self.root))
        snapshot = sibling.pending_snapshot(self.context, reference, "architect")
        self.plan.write_text(self.plan.read_text().replace("Architect initial draft", "Architect draft"))
        with self.assertRaises(sibling.RunbookError):
            sibling.acknowledge_owner_payload(self.context, reference, "architect", snapshot)
        self.assertTrue((self.root / ".planveyor.owner_answers").exists())
        self.plan.write_text(self.plan.read_text().replace("## Evidence",
            "- [2026-10-03 12:01] (Owner, summary_sha256=" + snapshot["binding"]["source_sha256"] + ")\n  > " + answer + "\n\n## Evidence"))
        sibling.acknowledge_owner_payload(self.context, reference, "architect", snapshot)
        self.assertFalse((self.root / ".planveyor.owner_answers").exists())
        self.assertNotIn("id=Q", self.plan.read_text())

    def test_machine_authority_question_only_delivers_native_payload(self):
        from test_plan_lint import _fixture_required_machine_authority_decision, _write_fixture_required_machine_authority_plan
        reference = str(self.plan.relative_to(self.root))
        decision = _fixture_required_machine_authority_decision(plan_rel=reference, decision_id="mad-261129-2255-f59-fixture", route_id="bound-answer")
        decision["owner_confirmation"]["state"] = "pending"
        _write_fixture_required_machine_authority_plan(self.root, plan_rel=reference, decision=decision,
                                                     status="Ready for Architect response")
        text = self.plan.read_text()
        text = text.replace("- [2026-08-14 18:21 MSK] (Owner -> Architect, id=Q5, blocker=no, needs_owner=no, status=closed) A: fixture\n", "")
        self.plan.write_text(text)
        initial = plan_status_oracle.oracle_result(self.plan)
        self.assertNotEqual(initial.machine_authority_decision_state, "frozen_confirmed")
        before = self.plan.read_bytes()
        self.answer("Owner actual decision", "Q5")
        self.assertEqual(self.plan.read_bytes(), before)
        snapshot = sibling.pending_snapshot(self.context, reference, "architect")
        self.assertEqual(snapshot["binding"]["authority_sha256"], plan_status_oracle.machine_authority_decision_sha256(decision))
        decision["owner_confirmation"]["state"] = "confirmed"
        text = self.plan.read_text().replace('"state": "pending"', '"state": "confirmed"')
        text = text.replace("## Suggestions log", "- [2026-10-03 12:01] (Owner -> Architect, id=Q5, status=closed)\n  > Owner actual decision\n\n## Suggestions log")
        self.plan.write_text(text)
        actual = plan_status_oracle.oracle_result(self.plan)
        self.assertEqual(actual.machine_authority_decision_state, "frozen_confirmed")
        # Full real oracle, rather than AnswerContext's lightweight Q&A projection.
        self.context.json_call = lambda *args: {"machine_authority_decision_state": actual.machine_authority_decision_state,
            "machine_authority_decision_carrier_sha256": actual.machine_authority_decision_carrier_sha256}
        sibling.acknowledge_owner_payload(self.context, reference, "architect", snapshot)
        self.assertFalse((self.root / ".planveyor.owner_answers").exists())

    def test_drift_during_input_refuses_without_overwriting_new_bytes(self):
        original = self.context.before_effect
        def drift():
            original()
            with self.plan.open("a") as handle:
                handle.write("Concurrent evidence.\n")
        self.context.before_effect = drift
        with self.assertRaisesRegex(sibling.RunbookError, "изменился"):
            self.answer("actual")
        self.assertIn("Concurrent evidence.", self.plan.read_text())
        self.assertEqual(plan_status_oracle.owner_qna_readback(self.plan.read_text())[0], "open")

    def test_literal_selector_refuses_missing_template_escape_and_symlink(self):
        (self.plan.parent / "link.md").symlink_to(self.plan)
        for reference in ("docs/plans/missing.md", "docs/plans/_template.md", "docs/plans/../plans/261003_1200_answer.md", "docs/plans/link.md", "/outside.md"):
            with self.subTest(reference=reference), self.assertRaises(sibling.RunbookError):
                self.context.literal_plan(reference)

    def test_init_identity_reads_global_config_and_ignores_repo_local_author(self):
        home = self.root / "fixture-home"
        home.mkdir()
        (home / ".gitconfig").write_text("[user]\n name = Real Global Owner\n email = real-global@example.invalid\n")
        git(self.root, "init", "--quiet")
        git(self.root, "config", "user.name", "Unrelated Local Owner")
        git(self.root, "config", "user.email", "local-only@example.invalid")
        with mock.patch.dict(os.environ, {"HOME": os.fspath(home)}):
            self.assertEqual(sibling.init_identity(self.context, None, None),
                             ("Real Global Owner", "real-global@example.invalid"))

    def test_ready_accepts_explicit_existing_cycle_selector(self):
        args = sibling.parser().parse_args(["--runtime-root", os.fspath(self.root / "runtime"),
                                            "--project-root", os.fspath(self.root), "ready", "--cycle",
                                            "11111111-1111-4111-8111-111111111111"])
        self.assertEqual(args.cycle, "11111111-1111-4111-8111-111111111111")

    def test_actual_authority_error_has_reason_code_and_no_answer_writes(self):
        from contract_authority_snapshot import parse_context_envelope
        # Use the real authority parser and exception, rather than a generic
        # RuntimeError or a fabricated CLI diagnostic.
        self.context.before_effect = lambda: parse_context_envelope("{}")
        original = self.plan.read_bytes()
        stderr = io.StringIO()
        with mock.patch.object(sibling, "Context", return_value=self.context), \
                mock.patch.object(sibling, "atomic_write") as writer, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(stderr):
            result = sibling.main(["--runtime-root", os.fspath(self.root / "runtime"),
                                   "--project-root", os.fspath(self.root),
                                   "answer", "Q1", "--text", "Actual Owner decision"])
        self.assertEqual(result, 3)
        self.assertIn("planveyor sibling: context_envelope_schema_invalid:", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())
        writer.assert_not_called()
        self.assertEqual(self.plan.read_bytes(), original)
        self.assertFalse((self.root / ".planveyor.owner_answers").exists())


class PublicSiblingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="sibling-public-", dir=Path(tempfile.gettempdir()).resolve())
        cls.root = Path(cls.temporary.name)
        cls.runtime = cls.root / "runtime"
        cls.outside = cls.root / "outside"
        cls.outside.mkdir()
        cls.home = cls.root / "home"
        cls.home.mkdir()
        cls.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        cls.env.update(HOME=os.fspath(cls.home), PATH=os.fspath(Path(sys.executable).parent) + os.pathsep + cls.env.get("PATH", ""))
        run(["git", "clone", "--quiet", "--no-local", os.fspath(ROOT), os.fspath(cls.runtime)], env=cls.env)
        changed = git(ROOT, "diff", "--name-only", "--diff-filter=AM").splitlines()
        additions = ["scripts/sibling_runbook.py", "scripts/sibling_closeout.py",
                     "docs/contract_notices/261129_2255_f59_manager_owner_answers.json"]
        additions += [os.fspath(path.relative_to(ROOT)) for path in (ROOT / "docs/contract_notices").glob("*human*sibling*.json")]
        for relative in dict.fromkeys(changed + additions):
            source = ROOT / relative
            if source.is_file():
                destination = cls.runtime / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
        # Provider-free native receipts still pass the real retained bridge
        # checker. The fixture replaces only the two live Architect sinks.
        facade_path = cls.runtime / "scripts/planveyor.zsh"
        fixture_adapter = '''
_planveyor_codex_session_stats_script() { print -r -- "$PLANVEYOR_RUNTIME_ROOT/scripts/sibling_fixture_stats.py"; }
planveyor_arch_init() {
  _planveyor_py_any - "$PLANVEYOR_CTX_JSON" "$PLANVEYOR_CTX_ROOT" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[2])
sid = "-".join(('11111111', '1111', '4111', '8111', '111111111111'))
receipt = root / ".planveyor.init_runs/by_sid" / sid / "meta.json"
receipt.parent.mkdir(parents=True, exist_ok=True)
receipt.write_text(json.dumps({"outcome":"success","sid":sid,"session_key":"architect","authority_context":json.loads(sys.argv[1])}))
(root / ".planveyor.session.architect").write_text(sid + "\\n")
with (root / ".fixture_init_calls").open("a") as handle: handle.write("architect\\n")
PY
}
planveyor_arch_initial() { print initial >> "$PLANVEYOR_CTX_ROOT/.fixture_role_calls"; }
planveyor_arch() { print status-driven >> "$PLANVEYOR_CTX_ROOT/.fixture_role_calls"; }
'''
        if getattr(cls, "actual_native_policy_sink", False):
            # Keep actual bootstrap/resume producers and their real receipts;
            # replace only the live native boundary, recording argv and stdin.
            fixture_adapter = NATIVE_POLICY_FIXTURE_ADAPTER
            (cls.runtime / "scripts/sibling_fixture_native.py").write_text(NATIVE_POLICY_FIXTURE_PROGRAM)
        facade_path.write_text(facade_path.read_text().replace(
            "_planveyor_authority_finalize_loaded_source || return $?", fixture_adapter + "\n_planveyor_authority_finalize_loaded_source || return $?"))
        if facade_path.read_text().replace(fixture_adapter + "\n", "", 1) != (ROOT / "scripts/planveyor.zsh").read_text():
            raise AssertionError("stale candidate adapter/policy source")
        (cls.runtime / "scripts/sibling_fixture_stats.py").write_text(
            NATIVE_POLICY_FIXTURE_STATS if getattr(cls, "actual_native_policy_sink", False)
            else "print('sid=fixture')\n")
        with (cls.runtime / "copier_template/.gitignore.jinja").open("a") as handle:
            handle.write("\n.fixture_init_calls\n.fixture_role_calls\n")
            if getattr(cls, "actual_native_policy_sink", False):
                handle.write(".fixture_native_calls\n.fixture_native_mode\n.fixture_stats_mode\n")
        # Keep the adapter commit reachable from a branch after an exact-SHA checkout.
        git(cls.runtime, "checkout", "--quiet", "-B", "main")
        git(cls.runtime, "add", "--all")
        git(cls.runtime, "commit", "--quiet", "-m", "Disposable human sibling command fixture")
        # Assert the candidate lineage before any consumer/bootstrap effects.
        cls.source_inventory = {}
        for relative in ("scripts/sibling_runbook.py", "scripts/planveyor/role_runtime.zsh",
                         "scripts/planveyor/session_init.zsh",
                         "bin/planveyor", "scripts/contract_authority_bridge.py",
                         "scripts/contract_authority_context.py", "scripts/contract_authority_snapshot.py"):
            candidate = (ROOT / relative).read_bytes()
            copied = (cls.runtime / relative).read_bytes()
            if candidate != copied:
                raise AssertionError("stale candidate fixture source: " + relative)
            if stat.S_IMODE((ROOT / relative).stat().st_mode) != stat.S_IMODE((cls.runtime / relative).stat().st_mode):
                raise AssertionError("stale candidate fixture mode: " + relative)
            cls.source_inventory[relative] = hashlib.sha256(candidate).hexdigest()
        if git(cls.runtime, "status", "--porcelain=v1"):
            raise AssertionError("candidate runtime must be clean before consumer init")
        cls.seed = cls.root / "seed"
        initialized = cls.facade("sibling", "init", os.fspath(cls.seed), "--author-name", "Actual Fixture Owner", "--author-email", "actual-fixture@example.invalid")
        if "Sibling создан" not in initialized.stdout:
            raise AssertionError(initialized.stdout)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    @classmethod
    def facade(cls, *args, cwd=None, input_text=None, check=True):
        return run([os.fspath(cls.runtime / "bin/planveyor"), *args], cwd=cwd or cls.outside,
                   env=cls.env, input_text=input_text, check=check)

    def target(self, name):
        target = self.root / name
        shutil.copytree(self.seed, target)
        return target

    def write_plan(self, target):
        reference = "docs/plans/261003_1200_public.md"
        (target / reference).write_text("# Plan: Public\n**Status:** Architect initial draft\n\n## Как я понял задачу\nBounded fixture task.\n\n## Q&A log\n- [2026-10-03 12:00] (Architect -> Owner) id=Q1 status=open: Actual question.\n", encoding="utf-8")
        return reference

    def test_init_from_non_git_cwd_commits_and_saves_actual_local_identity(self):
        target = self.seed
        self.assertEqual(git(target, "log", "-1", "--format=%an|%ae|%cn|%ce"),
                         "Actual Fixture Owner|actual-fixture@example.invalid|Actual Fixture Owner|actual-fixture@example.invalid")
        self.assertEqual(git(target, "config", "--local", "--get", "user.name"), "Actual Fixture Owner")
        self.assertEqual(git(target, "config", "--local", "--get", "user.email"), "actual-fixture@example.invalid")
        doctor = self.facade("--project", os.fspath(target), "planveyor_consumer_doctor")
        self.assertEqual(json.loads(doctor.stdout)["state"], "ok")
        self.assertEqual(git(target, "status", "--porcelain=v1"), "")

    def test_help_is_available_without_project_and_has_no_effects(self):
        before = git(self.seed, "status", "--porcelain=v1")
        for args in (("sibling", "--help"), ("sibling", "run", "--help"), ("sibling", "close", "--help"), ("help", "sibling")):
            with self.subTest(args=args):
                result = self.facade(*args)
                self.assertIn("usage:", result.stdout)
        self.assertEqual(git(self.seed, "status", "--porcelain=v1"), before)
        self.assertFalse((self.seed / ".planveyor.session.manager").exists())

    def test_tui_help_and_arguments_refuse_before_effects(self):
        target = self.target("tui-public-refusal")
        reference = self.write_plan(target)
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        (target / ".planveyor.owner_answers").write_text("TO=manager\nPLAN_PATH=" + reference + "\n---\nPending actual answer.\n")
        before = protected_inventory(target)
        for arguments in (("sibling", "--help"), ("sibling", "tui", "--help"),
                          ("help", "sibling")):
            result = self.facade(*arguments)
            self.assertIn("tui", result.stdout)
            self.assertIn("native_existing", result.stdout)
        for extra in ((reference,), ("--q",), ("--merge",), ("--cycle", "invalid"),
                      ("--followups-capture-cycle-id", "invalid"), ("--unknown",),
                      ("--runtime-root", os.fspath(self.runtime)),
                      ("--project-root", os.fspath(target)), ("--invocation-root", os.fspath(target))):
            with self.subTest(extra=extra):
                result = self.facade("sibling", "tui", *extra, cwd=target, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(protected_inventory(target), before)
        # An independent Git checkout without a consumer marker is an absent
        # consumer, not a pretend non-Git directory under a repo-local TMPDIR.
        absent = self.root / "tui-no-consumer"
        absent.mkdir()
        git(absent, "init", "--quiet")
        git(absent, "commit", "--quiet", "--allow-empty", "-m", "No consumer fixture")
        for cwd in (self.runtime, absent):
            with self.subTest(cwd=cwd.name):
                unchanged = protected_inventory(cwd)
                result = self.facade("sibling", "tui", cwd=cwd, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(protected_inventory(cwd), unchanged)
        self.assertEqual(protected_inventory(target), before)

    def test_plan_infers_project_from_nested_cwd_and_validates_before_pointer_write(self):
        target = self.target("plan-inference")
        reference = self.write_plan(target)
        nested = target / "docs/plans"
        result = self.facade("sibling", "plan", reference, cwd=nested)
        self.assertIn(reference, result.stdout)
        pointer = (target / ".planveyor.planpath").read_bytes()
        rejected = self.facade("sibling", "plan", "docs/plans/missing.md", cwd=nested, check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual((target / ".planveyor.planpath").read_bytes(), pointer)
        status = self.facade("sibling", "plan", cwd=nested)
        self.assertIn("Q1", status.stdout)

    def test_ambiguous_or_symlink_pointer_is_not_a_plan_selector(self):
        target = self.target("ambiguous-pointer")
        reference = self.write_plan(target)
        pointer = target / ".planveyor.planpath"
        pointer.write_text(reference + "\n" + reference + "\n")
        result = self.facade("sibling", "plan", cwd=target, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("неоднозначен", result.stderr)
        pointer.unlink()
        foreign = self.root / "foreign-pointer"
        foreign.write_text(reference + "\n")
        pointer.symlink_to(foreign)
        result = self.facade("sibling", "plan", cwd=target, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(foreign.read_text(), reference + "\n")

    def test_answer_through_attested_facade_serializes_actual_question(self):
        target = self.target("public-answer")
        reference = self.write_plan(target)
        path = target / reference
        path.write_text(path.read_text().replace("id=Q1", "id=Q101") + "- [2026-10-03 12:01] (Architect -> Owner, id=Q102, status=open) Q: Second question.\n")
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        for qid, answer in (("Q101", "Actual Owner decision"), ("Q102", "Second Owner decision")):
            with self.subTest(qid=qid):
                before = path.read_bytes()
                result = self.facade("sibling", "answer", qid, cwd=target, input_text=answer + "\n")
                self.assertIn("Ответ сохранён", result.stdout)
                self.assertEqual(path.read_bytes(), before)
                pending = target / ".planveyor.owner_answers"
                original = pending.read_bytes()
                snapshot = self.facade("--project", os.fspath(target), "sibling", "--internal", "owner-read", "architect", reference).stdout.strip()
                refused = self.facade("--project", os.fspath(target), "sibling", "--internal", "owner-ack", "architect", reference, snapshot, check=False)
                self.assertNotEqual(refused.returncode, 0)
                self.assertEqual(pending.read_bytes(), original)
                path.write_text(path.read_text() + "- [2026-10-03 12:02] (Owner -> Architect, id=" + qid + ", status=closed)\n  > " + answer + "\n")
                self.facade("--project", os.fspath(target), "sibling", "--internal", "owner-ack", "architect", reference, snapshot)
                self.assertFalse(pending.exists())
                self.assertFalse((target / ".planveyor.owner_answers.custody").exists())
                self.assertEqual(path.read_text().count("  > " + answer), 1)
                self.assertEqual([q.qid for q in plan_status_oracle.owner_qna_readback(path.read_text())[2]], ["Q102"] if qid == "Q101" else [])
        self.facade("--project", os.fspath(target), "planveyor_owner_answers_set", "coder", reference, input_text="Late coder response\n")
        body = self.facade("--project", os.fspath(target), "sibling", "--internal", "owner-for", "coder", reference, "peek").stdout
        self.assertEqual(body, "Late coder response")
        consumed = self.facade("--project", os.fspath(target), "sibling", "--internal", "owner-for", "coder", reference, "consume").stdout
        self.assertEqual(consumed, body)
        self.assertFalse((target / ".planveyor.owner_answers").exists())

        for retained in (False, True):
            with self.subTest(retained=retained):
                fixture = self.target("public-guard-" + str(retained))
                ref = self.write_plan(fixture)
                self.facade("--project", os.fspath(fixture), "sibling", "plan", ref)
                self.facade("--project", os.fspath(fixture), "sibling", "answer", "Q1", "--text", "Bound guard response")
                token = self.facade("--project", os.fspath(fixture), "sibling", "--internal", "owner-read", "architect", ref).stdout.strip()
                old = "docs/plans/261003_1201_decomposition_seed.md"
                new = "docs/plans/261003_1202_promoted.md"
                (fixture / old).write_bytes((fixture / ref).read_bytes())
                guard = fixture / ".planveyor.owner_answers.custody"
                guard.mkdir(mode=0o700)
                if retained:
                    (guard / "payload").write_bytes(b"Retained private Owner data.\n")
                before = protected_inventory(fixture)
                invocations = (("sibling", "answer", "Q1", "--text", "new"),
                               ("planveyor_owner_answers_set", "coder", ref),
                               ("planveyor_clear_owner_answers",),
                               ("sibling", "--internal", "owner-read", "architect", ref),
                               ("sibling", "--internal", "owner-manager-read", ref),
                               ("sibling", "--internal", "owner-ack", "architect", ref, token),
                               ("sibling", "--internal", "owner-for", "coder", ref, "consume"),
                               ("sibling", "--internal", "owner-for", "reviewer", ref, "peek"),
                               ("planveyor_decomposition_seed_promote", new, old))
                for arguments in invocations:
                    refused = self.facade("--project", os.fspath(fixture), *arguments, input_text="new\n", check=False)
                    self.assertNotEqual(refused.returncode, 0, arguments)
                    self.assertIn("custody", refused.stderr, arguments)
                    self.assertEqual(protected_inventory(fixture), before)
                print("F59_C1_OBSERVATION " + json.dumps({"case":"public-guard-retained" if retained else "public-guard-empty",
                    "guard_retained":guard.is_dir(), "actual_producer_refusals":len(invocations),
                    "protected_inventory_unchanged":protected_inventory(fixture)==before,
                    "private_sha256":hashlib.sha256((guard / "payload").read_bytes()).hexdigest() if retained else None}, sort_keys=True))

    def test_missing_identity_does_not_create_target_or_candidate(self):
        target = self.root / "no-identity"
        result = self.facade("sibling", "init", os.fspath(target), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("identity", result.stderr)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.root.glob(".no-identity-init-*")), [])

    def test_init_does_not_use_unrelated_repository_local_identity(self):
        elsewhere = self.root / "unrelated"
        elsewhere.mkdir()
        git(elsewhere, "init", "--quiet")
        git(elsewhere, "config", "user.name", "Unrelated Repo Owner")
        git(elsewhere, "config", "user.email", "unrelated@example.invalid")
        target = self.root / "wrong-identity"
        result = self.facade("sibling", "init", os.fspath(target), cwd=elsewhere, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(target.exists())

    def test_upgrade_inside_target_refuses_before_any_swap(self):
        target = self.target("upgrade-cwd")
        before = git(target, "rev-parse", "HEAD")
        result = self.facade("sibling", "upgrade", cwd=target / "docs", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Выйдите", result.stderr)
        self.assertEqual(git(target, "rev-parse", "HEAD"), before)
        self.assertEqual(list(self.root.glob(".upgrade-cwd-before-*")), [])

    def test_wrong_project_and_late_project_flag_do_not_start_roles(self):
        for arguments, cwd in ((("sibling", "run"), self.runtime), (("sibling", "run"), self.outside),
                                (("--project", os.fspath(self.seed), "sibling", "run", "--project", os.fspath(self.seed)), self.outside)):
            with self.subTest(arguments=arguments):
                result = self.facade(*arguments, cwd=cwd, check=False)
                self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.seed / ".planveyor.session.manager").exists())

    def test_reserved_context_selectors_refuse_without_other_project_effects(self):
        target = self.target("reserved-context")
        reference = self.write_plan(target)
        other = self.target("context-other")
        for selector in ("--runtime-root", "--project-root", "--invocation-root"):
            result = self.facade("--project", os.fspath(target), "sibling", selector,
                                 os.fspath(other), "plan", reference, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("reserved", result.stderr)
        self.assertFalse((target / ".planveyor.planpath").exists())
        self.assertFalse((other / ".planveyor.planpath").exists())

    def test_architect_wrong_status_refuses_before_native_init(self):
        target = self.target("wrong-role-status")
        reference = self.write_plan(target)
        path = target / reference
        path.write_text(path.read_text().replace("Architect initial draft", "Ready for Coder"))
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        result = self.facade("sibling", "architect", cwd=target, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((target / ".fixture_init_calls").exists())
        self.assertFalse((target / ".planveyor.session.architect").exists())

    def test_native_receipt_missing_stale_and_invalid_use_canonical_checker(self):
        target = self.target("native-receipt")
        reference = self.write_plan(target)
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        self.facade("sibling", "architect", cwd=target)
        self.facade("sibling", "architect", cwd=target)
        calls = target / ".fixture_init_calls"
        self.assertEqual(calls.read_text().splitlines(), ["architect"])
        receipt_path = target / ".planveyor.init_runs/by_sid/11111111-1111-4111-8111-111111111111/meta.json"
        # A valid same-root receipt becomes stale when the current contract's
        # entry HEAD/tree changes; no home migration or alternative model.
        git(target, "add", "--", reference)
        git(target, "commit", "--quiet", "-m", "Native receipt fixture plan")
        self.facade("sibling", "architect", cwd=target)
        self.assertEqual(calls.read_text().splitlines(), ["architect", "architect"])
        receipt = json.loads(receipt_path.read_text())
        receipt["session_key"] = "coder"
        receipt_path.write_text(json.dumps(receipt))
        before = calls.read_bytes()
        rejected = self.facade("sibling", "architect", cwd=target, check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("bind", rejected.stderr)
        self.assertEqual(calls.read_bytes(), before)

    def test_literal_help_answer_is_recorded_as_actual_text(self):
        target = self.target("help-text")
        reference = self.write_plan(target)
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        result = self.facade("sibling", "answer", "Q1", "--text", "help", cwd=target)
        self.assertIn("Ответ сохранён", result.stdout)
        self.assertNotIn("  > help\n", (target / reference).read_text())
        self.assertIn("\n---\nhelp\n", (target / ".planveyor.owner_answers").read_text())
        self.assertEqual(plan_status_oracle.owner_qna_readback((target / reference).read_text())[0], "open")

    def test_upgrade_from_outside_preserves_local_sections_and_selects_returned_plan(self):
        target = self.target("outside-upgrade")
        relative = "docs/playbooks/review_staged_or_commit.md"
        local = target / relative
        heading = consumer_contract.LOCAL_HEADINGS[0] + "\n"
        old = local.read_text()
        start = old.index(heading) + len(heading)
        end = old.find("\n## ", start)
        end = len(old) if end < 0 else end
        preserved = "Fixture stack rule: preserve the actual local bytes.\n"
        local.write_text(old[:start] + preserved + old[end:])
        git(target, "add", "--", relative)
        git(target, "commit", "--quiet", "-m", "Fixture local stack rule")
        notice = self.runtime / "docs/contract_notices/fixture-human-update.json"
        notice.write_text(json.dumps({"summary":"Fixture runtime update", "contract_changes":[],
                                     "engine_changes":["Fixture source increment"], "sibling_actions":["Review adaptation"],
                                     "checks":["Consumer doctor"]}))
        git(self.runtime, "add", "--", os.fspath(notice.relative_to(self.runtime)))
        git(self.runtime, "commit", "--quiet", "-m", "Disposable source update")
        try:
            result = self.facade("--project", os.fspath(target), "sibling", "upgrade")
            self.assertIn("адаптация ещё открыта", result.stdout)
            self.assertIn(preserved, (target / relative).read_text())
            pointer = self.facade("--project", os.fspath(target), "planveyor_planpath").stdout.strip()
            self.assertIn("contract_upgrade_", pointer)
            self.assertTrue((target / pointer).is_file())
            self.assertEqual(plan_status_oracle._status_norm_from_line(plan_status_oracle._scan_status_line((target / pointer).read_text())[1]), "architect initial draft")
            self.assertEqual(len(list(self.root.glob(".outside-upgrade-before-*"))), 1)
        finally:
            # Other tests continue using the originally delivered runtime pin.
            git(self.runtime, "reset", "--hard", "HEAD~1")


NATIVE_POLICY_FIXTURE_ADAPTER = '''
_planveyor_codex_session_stats_script() { print -r -- "$PLANVEYOR_RUNTIME_ROOT/scripts/sibling_fixture_stats.py"; }
_planveyor_codex() { _planveyor_py_any "$PLANVEYOR_RUNTIME_ROOT/scripts/sibling_fixture_native.py" "$@"; }
'''

def protected_inventory(target):
    """Exact protected bytes, including session/receipts, queue and Git state."""
    return {path.relative_to(target).as_posix(): path.read_bytes()
            for path in target.rglob("*") if path.is_file()}


NATIVE_POLICY_FIXTURE_STATS = '''import pathlib, sys
mode = pathlib.Path.cwd() / ".fixture_stats_mode"
value = mode.read_text().strip() if mode.exists() else "valid"
if value == "missing":
    mode.unlink()
    print("Session not found: fixture saved session")
    raise SystemExit(1)
if value == "error":
    print("fixture session checker failed")
    raise SystemExit(7)
print("sid=fixture")
'''


NATIVE_POLICY_FIXTURE_PROGRAM = '''import base64, json, pathlib, re, sys
argv = sys.argv[1:]
stdin = sys.stdin.read() if argv and argv[-1] == "-" else ""
payload = stdin if argv and argv[-1] == "-" else argv[-1]
header = payload.split("[ALWAYS START]", 1)[0]
role = re.search(r"^ROLE=(Architect|Manager)$", header, re.MULTILINE).group(1)
root = pathlib.Path.cwd()
calls = root / ".fixture_native_calls"
previous = [json.loads(line) for line in calls.read_text().splitlines()] if calls.exists() else []
with calls.open("a") as stream:
    stream.write(json.dumps({"argv": argv, "stdin": stdin, "payload": payload, "role": role}) + "\\n")
sid = {"Architect": "11111111-1111-4111-8111-111111111111", "Manager": "22222222-2222-4222-8222-222222222222"}[role]
if "resume" not in argv:
    count = sum(event["role"] == role and "resume" not in event["argv"] for event in previous)
    sid = sid[:-1] + str(int(sid[-1]) + count)
print("session id: " + sid)
if "resume" in argv:
    mode_path = root / ".fixture_native_mode"
    mode = mode_path.read_text().strip() if mode_path.exists() else "valid"
    if mode.startswith("drift"):
        runtime = pathlib.Path(re.search(r"^PLANVEYOR_RUNTIME_ROOT=(.+)$", header, re.MULTILINE).group(1))
        with (runtime / "scripts/sibling_runbook.py").open("a") as stream:
            stream.write("\\n# disposable client-boundary runtime drift\\n")
    if mode == "answer-apply":
        match = re.search(r"^(?:Owner answer snapshot \\(delivery data only\\): |OWNER_ANSWER_SNAPSHOT=)(.+)$", payload, re.MULTILINE)
        snapshot = json.loads(base64.b64decode(match.group(1)))
        plan = root / snapshot["plan"]
        body = plan.read_text()
        binding = snapshot["binding"]
        label = "id=" + binding["question_id"] + ", status=closed" if binding["question_id"] else "summary_sha256=" + binding["source_sha256"]
        entry = "- [2026-11-30 12:00] (Owner -> Architect, " + label + ")\\n"
        entry += "".join("  > " + line + "\\n" for line in snapshot["body"].splitlines())
        body += "\\n" + entry
        plan.write_text(body)
    if mode in {"error", "drift-error"}:
        print("fixture permission/client failure", file=sys.stderr)
        raise SystemExit(39)
'''


class NativeSiblingCommitPolicyTests(unittest.TestCase):
    """Inventory existing policy witnesses through the public native fixture.

    These are existing whole-method scenarios, not new tests or execution
    results. The current source supports documenting the scenarios intact;
    any future extraction needs separate source-backed justification.

    Public producers and fixture boundary:
    bin/planveyor enters planveyor_sibling in scripts/planveyor.zsh. Its
    invocation-local readonly, unexported policy selects human_explicit for
    sibling architect/run and native_existing for sibling tui before plan
    selection, session bootstrap/resume or Owner-answer consumption. The
    _planveyor_role_prompt_body reader rejects a missing/mutable/invalid
    sibling frame; outside that frame it selects native_existing regardless
    of the ambient selector. scripts/sibling_runbook.py and the authority
    context/bridge/snapshot retain their admission and runtime-pin guards.

    PublicSiblingTests.setUpClass checks candidate bytes/modes and clean
    runtime lineage before creating the consumer seed. The native adapter
    replaces only the external client/stats sinks, records argv/stdin/payload
    and supplies fixture SIDs. Real planveyor_arch_init, planveyor_arch_initial,
    planveyor_arch, planveyor_manager_init, planveyor_manager_collab_cmd,
    planveyor_manager_collab_tui and session/init capture remain producers.
    Provider-free producer coverage does not establish live provider readiness.
    native_receipt uses public planveyor_session and internal session-check:
    role/session_key/SID, success/exit_code=0, engaged project/runtime identity
    and canonical ready readback must agree; its return includes receipt bytes.

    Compound policy/transport/receipt contract:
    test_tui_cmd_architect_and_direct_policy_sequence_ignores_ambient
        starts without a Manager session. sibling run bootstraps once; the
    following sibling tui, sibling run, explicit-cycle sibling run and direct
    planveyor_manager_collab_tui produce six Manager events with policies
    human_explicit, human_explicit, native_existing, human_explicit,
    human_explicit, native_existing. Ambient human/native/invalid values do
    not choose these policies. Manager SID and receipt bytes remain unchanged.

    Both cold init events use the complete assert_init_event contract:
    Manager events[0] and the later Architect init have exact role/policy/runtime
    headers, one absolute existing file PYBIN identifying the selected Python
    by samefile, and no PLAN_PATH/PRE_STATUS_LINE/FOLLOWUPS_CAPTURE_CYCLE_ID
    header. argv[0] is exec, resume is absent from the entire argv, argv[-1] is
    '-', and stdin equals payload. MANAGER_CMD is absent from both header and
    payload trailer. After stripping trailing newlines, the body equals
    approved_init_body from the real sealed/pinned reader, not a guessed copy.

    Manager CMD events 1/3/4 use exec resume SID payload with empty stdin,
    current selected plan/status and MANAGER_CMD=run PLAN_PATH as trailer;
    only event 4 carries the explicit capture cycle. TUI events 2/5 use
    resume SID payload with empty stdin, one current policy/header/status,
    MANAGER_CMD=run and neither queue nor merge arguments. Header/body
    separation and unique expected header fields are checked by shared helpers.

    After changing the plan to Architect initial draft, sibling architect with
    invalid ambient policy adds two Architect events with one cold init and
    human_explicit policy. Its SID differs from Manager's; the resume is
    exec resume SID '-' with stdin=payload and current plan/status. The full
    all_events[:6] == events assertion preserves the Manager prefix through
    the Architect tail. Final Architect SID/receipt and Manager SID/receipt
    stay unchanged, and no queue exists. These guarantees belong together.

    Other existing whole-method witnesses (OLD=NEW for every method):
    test_tui_resolver_nested_and_explicit_second_checkout
        resolves sibling tui from a nested directory or explicit project,
        preserves Manager receipt identity and the other checkout's protected
        inventory; the header helper accepts a Python samefile alias and
        rejects an unrelated existing file.
    test_tui_markerless_legacy_refuses_before_session_effects
        removes the contract marker, then both sibling tui/run refuse with
        specific rc3 before client events or pending-answer/protected changes.
    test_tui_engaged_missing_session_bootstraps_only_through_facade
        first proves direct Manager TUI missing-session refusal is effect-free,
        then sibling tui performs real init/resume with approved body/header,
        canonical receipt/checker, unchanged plan/index and no queue.
    test_tui_reuses_receipt_and_refreshes_current_plan_payload
        repeats sibling tui and changes the selected plan/status: one init and
        the same Manager receipt survive; the last payload uses the current
        plan/status, omits the old plan header and creates no queue.
    test_tui_invalid_plan_session_and_foreign_receipts_are_effect_free
        refuses missing/malformed plan selection, malformed session, incompatible
        Manager mode and open Owner Q&A before new events/effects. Malformed,
        foreign-project and foreign-runtime receipts also preserve the entire
        protected inventory and existing event count.
    test_tui_process_exit_and_missing_saved_session_use_existing_checker
        reuses a valid saved SID after process exit; checker error7 and malformed
        receipt refuse without effects. A genuinely missing saved session then
        creates a second init and different SID, resumes that SID and no queue.
    test_tui_client_error_and_runtime_drift_preserve_native_outcome
        preserves error=39, drift=0 and drift-error=39 from the native sink.
        Runtime drift reports skipped posthooks; plan/index/HEAD and no-queue
        assertions remain, and finally restores only its disposable runtime.
    test_actual_architect_cold_init_and_reused_resume_get_current_human_policy
        uses sibling architect for cold init and reused resumes, including the
        Architect arch review body/status branch, human policy, '-' transport,
        current plan/status headers and the Architect session-key receipt.
    test_actual_manager_bootstrap_resume_and_explicit_cycle_keep_current_policy
        uses sibling run for cold init/resumes with human policy and current
        plan trailer; the cycle appears only in the explicitly selected call.
    test_direct_native_after_human_call_ignores_ambient_selector_and_history
        follows human sibling architect with direct planveyor_arch resume:
        ambient/history do not override native_existing; nothing is staged.
    test_direct_manager_resume_after_human_run_uses_fresh_native_policy
        follows human sibling run with direct planveyor_manager_collab_cmd:
        native policy, the same SID, current plan/trailer and no queue survive.
    test_ambient_selector_does_not_supply_direct_manager_bootstrap_authority
        gives each direct planveyor_manager_init ambient human/empty/unknown
        variant a fresh target/init receipt; every cold policy remains native.
    test_missing_mutable_and_invalid_sibling_selectors_refuse_before_child_or_answers
        uses separate invalid-frame runtime/target fixtures; sibling architect
        returns rc3 before child/session effects or answer/plan/HEAD/index changes.
    test_role_prompt_body_invalid_sibling_frame_returns_3_before_prompt_file_and_header
        invokes the real reader with missing/mutable/invalid sibling frames:
        rc3 precedes normalization, prompt-file selection, header output and
        effects. Valid-human, valid-native and ambient-native controls retain
        their expected policy/body while leaving consumer inventory unchanged.

    Each independent scenario owns its target, receipt and protected-effect
    inventory; cold-init/resume/readback and recovery/replay dependencies stay
    inside that scenario. Existing setup/teardown, hooks, canonical order and
    cleanup remain intact; methods do not pass mutable state to one another.
    Fake wrapper rc, environment presence, prompt prose or a prewritten receipt
    cannot replace the real producers, guards and canonical readbacks above.
    """
    actual_native_policy_sink = True
    setUpClass = PublicSiblingTests.__dict__["setUpClass"]
    tearDownClass = PublicSiblingTests.__dict__["tearDownClass"]
    facade = PublicSiblingTests.__dict__["facade"]
    target = PublicSiblingTests.target
    write_plan = PublicSiblingTests.write_plan

    def events(self, target):
        path = target / ".fixture_native_calls"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def selected(self, name, *, status="Architect initial draft"):
        target = self.target(name)
        reference = self.write_plan(target)
        path = target / reference
        body = path.read_text().replace("Architect initial draft", status)
        if status == "Blocked":
            # Exercise real Manager admission with an explicit allowed mode.
            body += "\n```json\n" + json.dumps({"plan_meta": {"cluster": "process", "required_manager_mode": "manager-collab"}}) + "\n```\n"
        path.write_text(body)
        self.facade("--project", os.fspath(target), "sibling", "plan", reference)
        return target, reference

    def payload_parts(self, payload):
        lines = payload.splitlines(keepends=True)
        boundary = next((index for index, line in enumerate(lines)
                         if line.rstrip("\r\n") == "[ALWAYS START]"), None)
        self.assertIsNotNone(boundary, "missing standalone control/body boundary")
        return [line.rstrip("\r\n") for line in lines[:boundary]], "".join(lines[boundary:])

    def assert_policy(self, event, expected):
        header, _ = self.payload_parts(event["payload"])
        self.assertEqual([line for line in header if line.startswith("COMMIT_POLICY=")],
                         ["COMMIT_POLICY=" + expected])

    def assert_payload_header(self, event, role, policy, *, reference=None, pre_status=None, cycle=None):
        header, _ = self.payload_parts(event["payload"])
        self.assertEqual(event["role"], role)
        pybin_lines = [line for line in header if line.startswith("PYBIN=")]
        self.assertEqual(len(pybin_lines), 1, "PYBIN")
        pybin = Path(pybin_lines[0].split("=", 1)[1])
        self.assertTrue(pybin.is_absolute(), "PYBIN must be absolute")
        self.assertTrue(pybin.is_file(), "PYBIN must exist as a file")
        self.assertTrue(pybin.samefile(sys.executable), "PYBIN must identify the selected executable")
        expected = {"ROLE": role,
                    "COMMIT_POLICY": policy, "PLANVEYOR_RUNTIME_ROOT": os.fspath(self.runtime),
                    "PLAN_PATH": reference, "PRE_STATUS_LINE": pre_status,
                    "FOLLOWUPS_CAPTURE_CYCLE_ID": cycle}
        for key, value in expected.items():
            self.assertEqual([line for line in header if line.startswith(key + "=")],
                             [] if value is None else [key + "=" + value], key)

    def current_status_line(self, target, reference):
        rows = [f"{index}:" + line for index, line in enumerate((target / reference).read_text().splitlines(), 1)
                if line.startswith("**Status:**")]
        self.assertEqual(len(rows), 1)
        return rows[0]

    def approved_init_body(self, target, role):
        from test_contract_authority_support import shell_loader_literal

        # The real reader selects the declared member under its sealed context
        # and runtime pin; a filesystem prompt copy is not the body oracle.
        command = shell_loader_literal(self.runtime) + '\nplanveyor_source_runtime "$1" || exit $?\n_planveyor_role_prompt_body "$2" init\n'
        result = run(["/bin/zsh", "-fc", command, "approved-init-body",
                      os.fspath(self.runtime / "scripts/planveyor.zsh"), role.lower()],
                     cwd=target, env=dict(self.env, PLANVEYOR_ROOT=os.fspath(self.runtime),
                                          PLANVEYOR_RUNTIME_ROOT=os.fspath(self.runtime)))
        header, body = self.payload_parts(result.stdout)
        self.assertEqual([line for line in header if line.startswith("PLANVEYOR_RUNTIME_ROOT=")],
                         ["PLANVEYOR_RUNTIME_ROOT=" + os.fspath(self.runtime)])
        return body.rstrip("\n")

    def assert_init_event(self, event, target, role, policy):
        self.assert_payload_header(event, role, policy)
        self.assertEqual(event["argv"][0], "exec")
        self.assertNotIn("resume", event["argv"])
        self.assertEqual(event["argv"][-1], "-")
        self.assertEqual(event["stdin"], event["payload"])
        header, body = self.payload_parts(event["payload"])
        self.assertFalse(any(line.startswith("MANAGER_CMD=") for line in header))
        self.assertFalse(event["payload"].rstrip().splitlines()[-1].startswith("MANAGER_CMD="))
        self.assertEqual(body.rstrip("\n"), self.approved_init_body(target, role))

    def tui_target(self, name):
        target, reference = self.selected(name, status="Blocked")
        path = target / reference
        path.write_text("\n".join(line for line in path.read_text().splitlines()
                                  if "id=Q1" not in line) + "\n")
        return target, reference

    def manager_receipt(self, target):
        return self.native_receipt(target, "manager")

    def native_receipt(self, target, role):
        # Native pointers carry metadata comments; use the actual public reader.
        sid = self.facade("--project", os.fspath(target), "planveyor_session", role).stdout.strip()
        path = target / ".planveyor.init_runs/by_sid" / sid / "meta.json"
        receipt = json.loads(path.read_text())
        self.assertEqual(receipt["sid"], sid)
        self.assertEqual(receipt["role"], role)
        self.assertEqual(receipt["session_key"], role)
        self.assertEqual(receipt["outcome"], "success")
        self.assertEqual(receipt["exit_code"], 0)
        self.assertEqual(receipt["authority_context"]["state"], "engaged")
        self.assertEqual(receipt["authority_context"]["project_root"], os.fspath(target))
        self.assertEqual(receipt["authority_context"]["runtime_pin"]["runtime_root"], os.fspath(self.runtime))
        checked = self.facade("--project", os.fspath(target), "sibling", "--internal",
                              "session-check", role, sid)
        self.assertEqual(checked.stdout.strip(), "ready")
        return sid, path.read_bytes()

    def assert_tui_payload(self, event, reference, status="Blocked"):
        self.assert_policy(event, "native_existing")
        self.assertEqual(event["role"], "Manager")
        self.assertEqual(event["argv"][0], "resume")
        self.assertEqual(event["argv"][-1], event["payload"])
        self.assertEqual(event["stdin"], "")
        header, _ = self.payload_parts(event["payload"])
        pre_status = [line for line in header if line.startswith("PRE_STATUS_LINE=")]
        self.assertEqual(len(pre_status), 1)
        self.assertRegex(pre_status[0], r"^PRE_STATUS_LINE=\d+:\*\*Status:\*\* " + status + "$")
        self.assert_payload_header(event, "Manager", "native_existing", reference=reference,
                                   pre_status=pre_status[0].split("=", 1)[1])
        self.assertEqual(event["payload"].rstrip().splitlines()[-1], "MANAGER_CMD=run")
        self.assertNotIn("--q", event["argv"])
        self.assertNotIn("--merge", event["argv"])

    def test_tui_resolver_nested_and_explicit_second_checkout(self):
        target, reference = self.tui_target("tui-resolver-one")
        other, _ = self.tui_target("tui-resolver-two")
        before = protected_inventory(other)
        self.facade("sibling", "tui", cwd=target / "docs/plans")
        identity = self.manager_receipt(target)
        self.facade("--project", os.fspath(target), "sibling", "tui", cwd=other / "docs")
        self.assertEqual(self.manager_receipt(target), identity)
        events = self.events(target)
        self.assertEqual(len(events), 3)
        self.assert_tui_payload(events[1], reference)
        self.assert_tui_payload(events[2], reference)
        self.assertEqual(protected_inventory(other), before)

        identity_directory = self.root / "python-identity"
        identity_directory.mkdir()
        alias = identity_directory / "python-alias"
        alias.symlink_to(Path(sys.executable).resolve())
        unrelated = identity_directory / "python-unrelated"
        unrelated.write_text("unrelated existing file\n")
        header, _ = self.payload_parts(events[2]["payload"])
        pybin_line = next(line for line in header if line.startswith("PYBIN="))
        pre_status = self.current_status_line(target, reference)
        for name, pybin in (("alias", alias), ("unrelated", unrelated)):
            with self.subTest(python_identity=name):
                event = dict(events[2], payload=events[2]["payload"].replace(
                    pybin_line + "\n", "PYBIN=" + os.fspath(pybin) + "\n", 1))
                if name == "alias":
                    self.assert_payload_header(event, "Manager", "native_existing",
                                               reference=reference, pre_status=pre_status)
                else:
                    with self.assertRaisesRegex(AssertionError, "PYBIN must identify the selected executable"):
                        self.assert_payload_header(event, "Manager", "native_existing",
                                                   reference=reference, pre_status=pre_status)

    def test_tui_markerless_legacy_refuses_before_session_effects(self):
        target, reference = self.tui_target("tui-markerless")
        marker = target / "docs/_meta/planveyor_contract_authority.v1.json"
        self.assertEqual(json.loads(marker.read_text())["schema_version"], 3)
        marker.unlink()  # Deliberate negative seed; baseline starts after deletion.
        (target / ".planveyor.owner_answers").write_text("TO=manager\nPLAN_PATH=" + reference + "\n---\nPreserve pending answer.\n")
        before = protected_inventory(target)
        for action in ("tui", "run"):
            with self.subTest(action=action):
                result = self.facade("sibling", action, cwd=target, check=False)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertIn("invalid or missing contract marker", result.stderr)
                self.assertNotIn("invalid choice", result.stderr)
                self.assertEqual(self.events(target), [])
                self.assertEqual(protected_inventory(target), before)

    def test_tui_engaged_missing_session_bootstraps_only_through_facade(self):
        target, reference = self.tui_target("tui-engaged-bootstrap")
        marker = json.loads((target / "docs/_meta/planveyor_contract_authority.v1.json").read_text())
        self.assertEqual(marker["schema_version"], 3)
        before = protected_inventory(target)
        refused = self.facade("--project", os.fspath(target), "planveyor_manager_collab_tui", check=False)
        self.assertEqual(refused.returncode, 1, refused.stderr)
        self.assertIn("Missing session id. Initialize it first: planveyor_manager_init", refused.stderr)
        self.assertEqual(protected_inventory(target), before)
        self.facade("sibling", "tui", cwd=target)
        events = self.events(target)
        self.assertEqual(len(events), 2)
        self.assert_init_event(events[0], target, "Manager", "native_existing")
        self.assert_tui_payload(events[1], reference)
        self.assert_payload_header(events[1], "Manager", "native_existing", reference=reference,
                                   pre_status=self.current_status_line(target, reference))
        sid, _ = self.manager_receipt(target)
        self.assertIn(sid, events[1]["argv"])
        self.assertFalse((target / ".planveyor.planqueue.json").exists())
        self.assertEqual((target / reference).read_bytes(), before[reference])
        self.assertEqual((target / ".git/index").read_bytes(), before[".git/index"])
        self.assertEqual(git(target, "diff", "--cached", "--name-only"), "")

    def test_tui_reuses_receipt_and_refreshes_current_plan_payload(self):
        target, reference = self.tui_target("tui-current-plan")
        self.facade("sibling", "tui", cwd=target)
        identity = self.manager_receipt(target)
        self.facade("sibling", "tui", cwd=target)
        next_ref = "docs/plans/261003_1201_second.md"
        (target / next_ref).write_text((target / reference).read_text().replace("Blocked", "Coder intake"))
        self.facade("sibling", "plan", next_ref, cwd=target)
        self.facade("sibling", "tui", cwd=target)
        self.assertEqual(self.manager_receipt(target), identity)
        events = self.events(target)
        self.assertEqual(len(events), 4)
        self.assertEqual(sum("resume" not in event["argv"] for event in events), 1)
        for event in events[1:3]:
            self.assert_tui_payload(event, reference)
        self.assert_tui_payload(events[3], next_ref, "Coder intake")
        self.assertNotIn("PLAN_PATH=" + reference + "\n", events[3]["payload"])
        self.assertFalse((target / ".planveyor.planqueue.json").exists())

    def test_tui_invalid_plan_session_and_foreign_receipts_are_effect_free(self):
        target, reference = self.tui_target("tui-initial-open-admitted")
        path = target / reference
        path.write_text(path.read_text().replace("Blocked", "Architect initial draft") +
            "- [2026-11-30 12:00] (Architect -> Owner, id=Q101, status=open) Q: First?\n")
        self.facade("sibling", "tui", cwd=target)
        self.assertEqual(len(self.events(target)), 2)
        self.assertIn("OWNER_INTERACTION_MODE=tui", self.events(target)[-1]["payload"])
        self.assertEqual(plan_status_oracle.owner_qna_readback(path.read_text())[0], "open")
        for name in ("missing-plan", "malformed-plan", "malformed-session", "incompatible-mode", "open-qna"):
            with self.subTest(name=name):
                target, reference = self.tui_target("tui-invalid-" + name)
                if name == "missing-plan":
                    (target / ".planveyor.planpath").unlink()
                elif name == "malformed-plan":
                    (target / ".planveyor.planpath").write_text(reference + "\n" + reference + "\n")
                elif name == "malformed-session":
                    (target / ".planveyor.session.manager").write_text("not-a-session\n")
                else:
                    path = target / reference
                    if name == "incompatible-mode":
                        path.write_text(path.read_text().replace("manager-collab", "manager-custom-pipeline"))
                    else:
                        path.write_text(path.read_text() + "- [2026-10-03 12:00] (Architect -> Owner, id=Q1, status=open) Q: Decide.\n")
                        self.assertEqual(plan_status_oracle.owner_qna_readback(path.read_text())[0], "open")
                (target / ".planveyor.owner_answers").write_text("TO=manager\nPLAN_PATH=" + reference + "\n---\nKeep answer.\n")
                before = protected_inventory(target)
                refused = self.facade("sibling", "tui", cwd=target, check=False)
                self.assertNotEqual(refused.returncode, 0, refused.stdout)
                self.assertEqual(self.events(target), [])
                self.assertEqual(protected_inventory(target), before)
        target, _ = self.tui_target("tui-invalid-receipts")
        self.facade("sibling", "tui", cwd=target)
        sid, original = self.manager_receipt(target)
        receipt = target / ".planveyor.init_runs/by_sid" / sid / "meta.json"
        other, _ = self.tui_target("tui-foreign-receipt")
        self.facade("sibling", "tui", cwd=other)
        _, foreign = self.manager_receipt(other)
        foreign_runtime = self.root / "tui-foreign-runtime"
        shutil.copytree(self.runtime, foreign_runtime)
        runtime_target, _ = self.tui_target("tui-foreign-runtime-owner")
        run([os.fspath(foreign_runtime / "bin/planveyor"), "--project", os.fspath(runtime_target), "sibling", "tui"],
            cwd=runtime_target, env=self.env)
        runtime_sid = run([os.fspath(foreign_runtime / "bin/planveyor"), "--project", os.fspath(runtime_target),
                           "planveyor_session", "manager"], cwd=runtime_target, env=self.env).stdout.strip()
        runtime_foreign = (runtime_target / ".planveyor.init_runs/by_sid" / runtime_sid / "meta.json").read_bytes()
        self.assertEqual(json.loads(runtime_foreign)["authority_context"]["runtime_pin"]["runtime_root"], os.fspath(foreign_runtime))
        for name, body in (("malformed", b"{broken"), ("foreign-project", foreign),
                           ("foreign-runtime", runtime_foreign)):
            with self.subTest(receipt=name):
                receipt.write_bytes(body)
                (target / ".planveyor.owner_answers").write_text("TO=manager\n---\nKeep receipt-bound answer.\n")
                before = protected_inventory(target)
                refused = self.facade("sibling", "tui", cwd=target, check=False)
                self.assertNotEqual(refused.returncode, 0)
                if name.startswith("foreign"):
                    self.assertIn("Receipt принадлежит другому project/runtime", refused.stderr)
                self.assertEqual(protected_inventory(target), before)
                self.assertEqual(len(self.events(target)), 2)
        receipt.write_bytes(original)

    def test_tui_process_exit_and_missing_saved_session_use_existing_checker(self):
        target, reference = self.tui_target("tui-session-loss")
        self.facade("sibling", "tui", cwd=target)
        identity = self.manager_receipt(target)
        # The external process ended; the saved SID remains valid.
        self.facade("sibling", "tui", cwd=target)
        self.assertEqual(self.manager_receipt(target), identity)
        mode = target / ".fixture_stats_mode"
        mode.write_text("error\n")
        before = protected_inventory(target)
        refused = self.facade("sibling", "tui", cwd=target, check=False)
        self.assertEqual(refused.returncode, 7, refused.stderr)
        self.assertIn("fixture session checker failed", refused.stderr)
        self.assertEqual(protected_inventory(target), before)
        mode.unlink()
        receipt_path = target / ".planveyor.init_runs/by_sid" / identity[0] / "meta.json"
        receipt_path.write_text("{invalid receipt")
        before = protected_inventory(target)
        refused = self.facade("sibling", "tui", cwd=target, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(protected_inventory(target), before)
        self.assertEqual(len(self.events(target)), 3)
        receipt_path.write_bytes(identity[1])
        mode.write_text("missing\n")
        self.facade("sibling", "tui", cwd=target)
        current = self.manager_receipt(target)
        self.assertNotEqual(current[0], identity[0])
        events = self.events(target)
        self.assertEqual(len(events), 5)
        self.assertEqual(sum("resume" not in event["argv"] for event in events), 2)
        self.assert_tui_payload(events[-1], reference)
        self.assertIn(current[0], events[-1]["argv"])
        self.assertFalse((target / ".planveyor.planqueue.json").exists())

    def test_tui_cmd_architect_and_direct_policy_sequence_ignores_ambient(self):
        target, reference = self.tui_target("tui-mode-sequence")
        self.assertFalse((target / ".planveyor.session.manager").exists())
        self.facade("sibling", "run", cwd=target)
        identity = self.manager_receipt(target)
        for action, ambient in (("tui", "human_explicit"), ("run", "native_existing")):
            run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "sibling", action],
                cwd=target, env=dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY=ambient))
        self.facade("sibling", "run", "--followups-capture-cycle-id", "33333333-3333-4333-8333-333333333333", cwd=target)
        run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "planveyor_manager_collab_tui"],
            cwd=target, env=dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY="invalid"))
        self.assertEqual(self.manager_receipt(target), identity)
        events = self.events(target)
        self.assertEqual(len(events), 6)
        self.assertEqual(sum("resume" not in event["argv"] for event in events), 1)
        for event, policy in zip(events, ("human_explicit", "human_explicit", "native_existing",
                                          "human_explicit", "human_explicit", "native_existing")):
            self.assert_policy(event, policy)
        self.assert_init_event(events[0], target, "Manager", "human_explicit")
        pre_status = self.current_status_line(target, reference)
        self.assertTrue(pre_status.endswith("**Status:** Blocked"))
        cycle = "33333333-3333-4333-8333-333333333333"
        for index in (1, 3, 4):
            event = events[index]
            self.assert_payload_header(event, "Manager", "human_explicit", reference=reference,
                                       pre_status=pre_status, cycle=cycle if index == 4 else None)
            self.assertEqual(event["argv"][0], "exec")
            self.assertEqual(event["argv"][-3:], ["resume", identity[0], event["payload"]])
            self.assertEqual(event["stdin"], "")
            self.assertEqual(event["payload"].rstrip().splitlines()[-1], "MANAGER_CMD=run " + reference)
        for event in (events[2], events[5]):
            self.assert_tui_payload(event, reference)
            self.assert_payload_header(event, "Manager", "native_existing", reference=reference,
                                       pre_status=pre_status)
            self.assertEqual(event["argv"][-2:], [identity[0], event["payload"]])
        plan = target / reference
        plan.write_text(plan.read_text().replace("Blocked", "Architect initial draft"))
        self.assertFalse((target / ".planveyor.session.architect").exists())
        run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "sibling", "architect"],
            cwd=target, env=dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY="invalid"))
        all_events = self.events(target)
        self.assertEqual(all_events[:6], events)
        architect_events = all_events[6:]
        self.assertEqual(len(architect_events), 2)
        self.assertEqual(sum("resume" not in event["argv"] for event in architect_events), 1)
        architect_identity = self.native_receipt(target, "architect")
        self.assertNotEqual(architect_identity[0], identity[0])
        self.assert_init_event(architect_events[0], target, "Architect", "human_explicit")
        architect_resume = architect_events[1]
        architect_status = self.current_status_line(target, reference)
        self.assertTrue(architect_status.endswith("**Status:** Architect initial draft"))
        self.assert_payload_header(architect_resume, "Architect", "human_explicit", reference=reference,
                                   pre_status=architect_status)
        self.assertEqual(architect_resume["argv"][0], "exec")
        self.assertEqual(architect_resume["argv"][-3:], ["resume", architect_identity[0], "-"])
        self.assertEqual(architect_resume["stdin"], architect_resume["payload"])
        self.assertEqual(self.native_receipt(target, "architect"), architect_identity)
        self.assertEqual(self.manager_receipt(target), identity)
        self.assertFalse((target / ".planveyor.planqueue.json").exists())

        ordinary, ordinary_ref = self.tui_target("policy-manager-ordinary-owner-channel")
        self.facade("--project", os.fspath(ordinary), "planveyor_owner_answers_set", "coder", ordinary_ref, input_text="Ordinary coder input\n")
        pending = ordinary / ".planveyor.owner_answers"
        saved = pending.read_bytes()
        self.facade("sibling", "run", cwd=ordinary)
        self.facade("sibling", "tui", cwd=ordinary)
        self.assertEqual(pending.read_bytes(), saved)
        self.assertEqual(len(self.events(ordinary)), 3)
        for event in self.events(ordinary):
            self.assertEqual(event["role"], "Manager")
            self.assertNotIn("OWNER_ANSWER_SNAPSHOT=", event["payload"])
            self.assertNotIn("Ordinary coder input", event["payload"])

    def test_tui_client_error_and_runtime_drift_preserve_native_outcome(self):
        source = self.runtime / "scripts/sibling_runbook.py"
        original = source.read_bytes()
        for mode, expected_rc in (("error", 39), ("drift", 0), ("drift-error", 39)):
            with self.subTest(mode=mode):
                target, reference = self.tui_target("tui-native-outcome-" + mode)
                (target / ".fixture_native_mode").write_text(mode)
                before = protected_inventory(target)
                try:
                    result = self.facade("sibling", "tui", cwd=target, check=False)
                    self.assertEqual(result.returncode, expected_rc, result.stderr)
                    if mode.startswith("drift"):
                        self.assertIn("runtime_changed_after_resume; manager_rc=" + str(expected_rc) + "; posthooks=skipped", result.stderr)
                        self.assertNotIn("Plan status (post):", result.stderr)
                        after = protected_inventory(target)
                        self.assertEqual({name: body for name, body in after.items() if name.startswith(".planveyor.collab")},
                                         {name: body for name, body in before.items() if name.startswith(".planveyor.collab")})
                    else:
                        self.assertIn("fixture permission/client failure", result.stderr)
                    self.assertNotIn("План:", result.stdout)
                    self.assertEqual(len(self.events(target)), 2)
                    self.assert_tui_payload(self.events(target)[1], reference)
                    self.assertEqual((target / reference).read_bytes(), before[reference])
                    self.assertEqual((target / ".git/index").read_bytes(), before[".git/index"])
                    self.assertEqual((target / ".git/HEAD").read_bytes(), before[".git/HEAD"])
                    self.assertFalse((target / ".planveyor.planqueue.json").exists())
                finally:
                    # Only the disposable fake-client drift is restored.
                    source.write_bytes(original)

    def test_actual_architect_cold_init_and_reused_resume_get_current_human_policy(self):
        target, reference = self.selected("policy-architect")
        self.facade("sibling", "architect", cwd=target)
        self.facade("sibling", "architect", cwd=target)
        plan = target / reference
        plan.write_text(plan.read_text().replace("Architect initial draft", "Architect arch review"))
        self.facade("sibling", "architect", cwd=target)
        events = self.events(target)
        self.assertEqual(len(events), 4, events)
        self.assertTrue(all(event["role"] == "Architect" for event in events))
        self.assertNotIn("resume", events[0]["argv"])
        for event in events:
            self.assert_policy(event, "human_explicit")
        for event in events[1:]:
            self.assertIn("resume", event["argv"])
            self.assertIn("PLAN_PATH=" + reference, event["payload"])
            self.assertEqual(event["argv"][-1], "-")
        for event in events[1:3]:
            self.assertRegex(event["payload"], r"(?m)^PRE_STATUS_LINE=\d+:\*\*Status:\*\* Architect initial draft$")
        self.assertRegex(events[-1]["payload"], r"(?m)^PRE_STATUS_LINE=\d+:\*\*Status:\*\* Architect arch review$")
        self.assertIn("[E_ARCH_REVIEW]", events[-1]["payload"])
        receipt = target / ".planveyor.init_runs/by_sid/11111111-1111-4111-8111-111111111111/meta.json"
        self.assertEqual(json.loads(receipt.read_text())["session_key"], "architect")
        delivery, delivery_ref = self.selected("policy-architect-bound-delivery")
        verbatim = r"Bound Owner response\n-n"
        self.facade("sibling", "answer", "Q1", "--text", verbatim, cwd=delivery)
        pending = delivery / ".planveyor.owner_answers"
        original = pending.read_bytes()
        for mode, expected_rc in (("error", 39), ("valid", 3)):
            with self.subTest(delivery=mode):
                (delivery / ".fixture_native_mode").write_text(mode)
                refused = self.facade("sibling", "architect", cwd=delivery, check=False)
                self.assertEqual(refused.returncode, expected_rc, refused.stderr)
                self.assertEqual(pending.read_bytes(), original)
        (delivery / ".fixture_native_mode").write_text("answer-apply")
        self.facade("sibling", "architect", cwd=delivery)
        self.assertFalse(pending.exists())
        self.assertEqual((delivery / delivery_ref).read_text().count("  > " + verbatim), 1)
        self.assertIn("Owner answers (verbatim):\n" + verbatim, self.events(delivery)[-1]["payload"])

    def test_actual_manager_bootstrap_resume_and_explicit_cycle_keep_current_policy(self):
        target, reference = self.selected("policy-manager", status="Blocked")
        cycle = "33333333-3333-4333-8333-333333333333"
        self.facade("sibling", "run", cwd=target)
        self.facade("sibling", "run", "--followups-capture-cycle-id", cycle, cwd=target)
        events = self.events(target)
        self.assertEqual(len(events), 3, events)
        self.assertTrue(all(event["role"] == "Manager" for event in events))
        self.assertNotIn("resume", events[0]["argv"])
        for event in events:
            self.assert_policy(event, "human_explicit")
        for event in events[1:]:
            self.assertIn("resume", event["argv"])
            self.assertIn("PLAN_PATH=" + reference, event["payload"])
            self.assertEqual(event["payload"].rstrip().splitlines()[-1], "MANAGER_CMD=run " + reference)
        self.assertIn("FOLLOWUPS_CAPTURE_CYCLE_ID=" + cycle, events[-1]["payload"])
        self.assertNotIn("FOLLOWUPS_CAPTURE_CYCLE_ID=", events[1]["payload"])

    def test_direct_native_after_human_call_ignores_ambient_selector_and_history(self):
        target, _ = self.selected("policy-direct")
        self.facade("sibling", "architect", cwd=target)
        first = self.events(target)
        self.assertEqual(len(first), 2)
        for event in first:
            self.assert_policy(event, "human_explicit")
        direct_env = dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY="human_explicit")
        result = run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "planveyor_arch"], cwd=target, env=direct_env)
        self.assertEqual(result.returncode, 0)
        events = self.events(target)
        self.assertEqual(len(events), 3)
        self.assert_policy(events[-1], "native_existing")
        self.assertIn("resume", events[-1]["argv"])
        self.assertEqual(git(target, "diff", "--cached", "--name-only"), "")

    def test_direct_manager_resume_after_human_run_uses_fresh_native_policy(self):
        target, reference = self.selected("policy-direct-manager-resume", status="Blocked")
        self.facade("sibling", "run", cwd=target)
        first = self.events(target)
        self.assertEqual(len(first), 2, first)
        for event in first:
            self.assert_policy(event, "human_explicit")
        direct_env = dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY="human_explicit")
        run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "planveyor_manager_collab_cmd", "run", reference],
            cwd=target, env=direct_env)
        events = self.events(target)
        self.assertEqual(len(events), 3, events)
        self.assert_policy(events[-1], "native_existing")
        self.assertIn("resume", events[-1]["argv"])
        self.assertEqual(events[-1]["argv"][events[-1]["argv"].index("resume") + 1],
                         first[-1]["argv"][first[-1]["argv"].index("resume") + 1])
        self.assertIn("PLAN_PATH=" + reference, events[-1]["payload"])
        self.assertEqual(events[-1]["payload"].rstrip().splitlines()[-1], "MANAGER_CMD=run " + reference)
        self.assertFalse((target / ".planveyor.planqueue.json").exists())

    def test_ambient_selector_does_not_supply_direct_manager_bootstrap_authority(self):
        for index, value in enumerate(("human_explicit", "", "unknown")):
            with self.subTest(value=value):
                # Each cold bootstrap owns a fresh target and init receipt.
                target, _ = self.selected("policy-direct-manager-" + str(index), status="Blocked")
                direct_env = dict(self.env, PLANVEYOR_SIBLING_COMMIT_POLICY=value)
                run([os.fspath(self.runtime / "bin/planveyor"), "--project", os.fspath(target), "planveyor_manager_init"], cwd=target, env=direct_env)
                self.assert_policy(self.events(target)[-1], "native_existing")

    def test_missing_mutable_and_invalid_sibling_selectors_refuse_before_child_or_answers(self):
        original = '    local -r +x PLANVEYOR_SIBLING_COMMIT_POLICY="$sibling_commit_policy" || return 3\n'
        variants = {
            "missing": "",
            "mutable": '    local +x PLANVEYOR_SIBLING_COMMIT_POLICY="$sibling_commit_policy"\n',
            "invalid": "    local -r +x PLANVEYOR_SIBLING_COMMIT_POLICY=invalid || return 3\n",
        }
        self.assertEqual(git(self.runtime, "status", "--porcelain=v1"), "")
        for name, replacement in variants.items():
            with self.subTest(name=name):
                runtime = self.root / ("policy-invalid-runtime-" + name)
                shutil.copytree(self.runtime, runtime)
                source = runtime / "scripts/planveyor.zsh"
                body = source.read_text()
                self.assertEqual(body.count(original), 1)
                source.write_text(body.replace(original, replacement, 1))
                git(runtime, "add", "--", "scripts/planveyor.zsh")
                git(runtime, "commit", "--quiet", "-m", "Disposable invalid scope fixture")
                target = self.root / ("policy-invalid-target-" + name)
                command = [os.fspath(runtime / "bin/planveyor")]
                run(command + ["sibling", "init", os.fspath(target), "--author-name", "Fixture Owner",
                               "--author-email", "fixture@example.invalid"], cwd=self.outside, env=self.env)
                reference = self.write_plan(target)
                run(command + ["--project", os.fspath(target), "sibling", "plan", reference], cwd=self.outside, env=self.env)
                answers = target / ".planveyor.owner_answers"
                answers.write_text("TO=architect\nPLAN_PATH=" + reference + "\n---\nActual pending decision.\n")
                before = answers.read_bytes(), (target / reference).read_bytes(), git(target, "rev-parse", "HEAD"), (target / ".git/index").read_bytes()
                result = run(command + ["sibling", "architect"], cwd=target, env=self.env, check=False)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertIn("invalid invocation commit policy", result.stderr)
                self.assertEqual((answers.read_bytes(), (target / reference).read_bytes(), git(target, "rev-parse", "HEAD"), (target / ".git/index").read_bytes()), before)
                self.assertEqual(self.events(target), [])
                self.assertFalse((target / ".planveyor.session.architect").exists())


    def test_role_prompt_body_invalid_sibling_frame_returns_3_before_prompt_file_and_header(self):
        from test_contract_authority_support import shell_loader_literal

        target, reference = self.selected("policy-prompt-backstop")
        answers = target / ".planveyor.owner_answers"
        answers.write_text("TO=architect\nPLAN_PATH=" + reference + "\n---\nActual pending decision.\n")

        def inventory():
            return {
                os.fspath(path.relative_to(target)): (
                    path.read_bytes(), path.stat().st_mode, path.stat().st_mtime_ns
                )
                for path in target.rglob("*") if path.is_file()
            }

        before = inventory()
        environment = dict(self.env, PLANVEYOR_RUNTIME_ROOT=os.fspath(self.runtime))
        environment.pop("PLANVEYOR_SIBLING_COMMIT_POLICY", None)
        prefix = shell_loader_literal(self.runtime) + r'''
planveyor_source_runtime "$1" || exit $?
typeset -r policy_effects="$2"
functions -c _planveyor_normalize_role_id _fixture_policy_normalize_original || exit $?
functions -c _planveyor_prompt_file_for_role_phase _fixture_policy_prompt_original || exit $?
_planveyor_normalize_role_id() {
  print -r -- normalize >> "$policy_effects"
  _fixture_policy_normalize_original "$@"
}
_planveyor_prompt_file_for_role_phase() {
  print -r -- prompt-file >> "$policy_effects"
  _fixture_policy_prompt_original "$@"
}
'''
        variants = {
            "missing": "",
            "mutable": "local +x PLANVEYOR_SIBLING_COMMIT_POLICY=human_explicit;",
            "invalid": "local -r +x PLANVEYOR_SIBLING_COMMIT_POLICY=invalid;",
        }
        for name, declaration in variants.items():
            with self.subTest(name=name):
                effects = self.root / ("policy-prompt-effects-" + name)
                command = prefix + "planveyor_sibling() { " + declaration + (
                    " _planveyor_role_prompt_body architect init; }; planveyor_sibling"
                )
                result = run(["/bin/zsh", "-fc", command, "policy-backstop",
                              os.fspath(self.runtime / "scripts/planveyor.zsh"), os.fspath(effects)],
                             cwd=target, env=environment, check=False)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertIn("invalid invocation commit policy", result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertFalse(effects.exists())
                self.assertEqual(self.events(target), [])
                self.assertEqual(inventory(), before)
                self.assertFalse((target / ".planveyor.session.architect").exists())

        for name, call, policy in (
            ("valid-human", "planveyor_sibling() { local -r +x PLANVEYOR_SIBLING_COMMIT_POLICY=human_explicit; "
             "_planveyor_role_prompt_body architect init; }; planveyor_sibling", "human_explicit"),
            ("valid-native", "planveyor_sibling() { local -r +x PLANVEYOR_SIBLING_COMMIT_POLICY=native_existing; "
             "_planveyor_role_prompt_body manager init; }; planveyor_sibling", "native_existing"),
            ("ambient-native", "export PLANVEYOR_SIBLING_COMMIT_POLICY=human_explicit; "
             "_planveyor_role_prompt_body architect init", "native_existing"),
        ):
            with self.subTest(name=name):
                effects = self.root / ("policy-prompt-effects-" + name)
                result = run(["/bin/zsh", "-fc", prefix + call, "policy-backstop",
                              os.fspath(self.runtime / "scripts/planveyor.zsh"), os.fspath(effects)],
                             cwd=target, env=environment)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines()[0], "COMMIT_POLICY=" + policy)
                self.assertIn("PLANVEYOR_RUNTIME_ROOT=" + os.fspath(self.runtime), result.stdout)
                self.assertIn("[ALWAYS START]", result.stdout)
                self.assertIn("normalize", effects.read_text().splitlines())
                self.assertIn("prompt-file", effects.read_text().splitlines())
                self.assertEqual(self.events(target), [])
                self.assertEqual(inventory(), before)


if __name__ == "__main__":
    unittest.main()
