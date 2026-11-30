#!/usr/bin/env python3
"""Human commands that present the existing Planveyor sibling workflow."""
from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
from datetime import datetime
import json
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

import consumer_contract
import plan_status_oracle
from contract_authority_snapshot import ContractAuthorityError


class RunbookError(RuntimeError):
    pass


class Context:
    def __init__(self, runtime: Path, project: Path, invocation: Path | None = None):
        self.runtime = runtime
        self.project = project
        self.invocation = invocation or project
        self.facade = runtime / "bin/planveyor"

    def fail(self, message: str):
        raise RunbookError(message)

    def call(self, command: str, *arguments: str, capture: bool = True,
             input_text: str | None = None, check: bool = True,
             project: Path | None = None) -> subprocess.CompletedProcess[str]:
        # Every short-lived facade child gets a fresh attested runtime and a
        # literal project. The original upgrade caller must remain outside it.
        done = subprocess.run(
            [os.fspath(self.facade), "--project", os.fspath(project or self.project), command, *arguments],
            cwd=self.runtime, text=True, capture_output=capture, input=input_text,
            check=False,
        )
        if check and done.returncode:
            self.fail((done.stderr or done.stdout or f"Команда {command} завершилась с кодом {done.returncode}.").strip())
        return done

    def json_call(self, command: str, *arguments: str, **options) -> dict:
        done = self.call(command, *arguments, **options)
        try:
            value = json.loads(done.stdout)
        except (ValueError, TypeError):
            self.fail(f"Команда {command} не вернула корректный readback.")
        if not isinstance(value, dict):
            self.fail(f"Команда {command} вернула неоднозначный readback.")
        return value

    def git(self, *arguments: str, root: Path | None = None) -> subprocess.CompletedProcess[str]:
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        done = subprocess.run(["git", "-C", os.fspath(root or self.project), *arguments],
                              text=True, capture_output=True, env=env, check=False)
        if done.returncode:
            self.fail(done.stderr.strip() or "Git не смог прочитать выбранный checkout.")
        return done

    def require_project(self) -> None:
        if self.project == self.runtime:
            self.fail("Войдите в sibling checkout или задайте --project.")
        try:
            consumer_contract.canonical_external(os.fspath(self.project), self.runtime, must_exist=True)
            consumer_contract.ensure_git_root(self.project)
            consumer_contract.marker_answers(self.project, self.runtime)
        except consumer_contract.ContractError as exc:
            self.fail(str(exc))

    def literal_plan(self, reference: str) -> str:
        if not reference or any(character in reference for character in "\x00\r\n"):
            self.fail("Укажите один существующий plan в docs/plans.")
        path = Path(reference)
        if path.is_absolute():
            try:
                reference = os.fspath(path.relative_to(self.project))
            except ValueError:
                self.fail("Plan находится за пределами выбранного sibling.")
        parts = reference.split("/")
        if (parts[:2] != ["docs", "plans"] or any(part in {"", ".", ".."} for part in parts)
                or not reference.endswith(".md") or parts[-1].startswith("_")):
            self.fail("Выберите literal plan docs/plans/NAME.md; шаблон и обход пути недопустимы.")
        selected, _, error = consumer_contract.selected_path(self.project, reference)
        if error or selected is None:
            self.fail("Plan отсутствует, недоступен или содержит symlink.")
        return reference

    def plan(self, reference: str | None = None) -> tuple[str, dict]:
        self.require_project()
        if reference is None:
            pointer, metadata, error = consumer_contract.selected_path(self.project, ".planveyor.planpath")
            if error or pointer is None or metadata is None:
                self.fail("Текущий plan не выбран или pointer повреждён. Выполните planveyor sibling plan docs/plans/NAME.md.")
            body, error = consumer_contract.read_selected_file(pointer, metadata)
            if error or body is None:
                self.fail("Не удалось прочитать current plan pointer.")
            try:
                selected = [line for line in body.decode("utf-8").splitlines() if line.strip() and not line.lstrip().startswith("#")]
            except UnicodeDecodeError:
                self.fail("Current plan pointer не является UTF-8.")
            if len(selected) != 1:
                self.fail("Current plan pointer неоднозначен; выберите один plan явно.")
            done = self.call("planveyor_planpath", check=False)
            if done.returncode:
                self.fail("Текущий plan не выбран. Выполните planveyor sibling plan docs/plans/NAME.md.")
            reference = done.stdout.strip()
            if reference != selected[0]:
                self.fail("Current plan pointer изменился при чтении; повторите команду.")
        reference = self.literal_plan(reference)
        oracle = self.json_call("planveyor_plan_status_oracle", "--json", "--current-state", reference)
        if not isinstance(oracle.get("status_norm"), str) or not oracle["status_norm"]:
            self.fail("Oracle не подтверждает единственный status выбранного plan.")
        if oracle.get("owner_qna_readback_state") == "blocked":
            self.fail("Canonical Q&A повреждён: " + str(oracle.get("owner_qna_readback_reason", "blocked")))
        return reference, oracle

    def before_effect(self) -> None:
        from contract_authority_context import context_for_reader, validate_before_effect
        validate_before_effect(context_for_reader(self.project))

    def set_status(self, plan: str, status: str) -> None:
        if status != "Done":
            self.fail("Удобная команда не изменяет этот status.")
        self.call("sibling", "--internal", "set-done", self.literal_plan(plan))

    def run_native_session(self, role: str, plan: str, arguments: list[str]):
        if role != "manager" or arguments[:2] != ["run", plan]:
            self.fail("Недопустимый native Manager вызов.")
        return self.call("sibling", "run", *arguments[2:], capture=False)


def show_plan(reference: str, oracle: dict, context: Context | None = None) -> dict:
    print(f"План: {reference}\nСтатус: {oracle['status_norm']}")
    if context is not None and oracle["status_norm"] in {"done", "superseded"}:
        from sibling_closeout import _correction_outcome, _cycle, _docs
        outcome = _correction_outcome(reference, _docs(context, reference, _cycle(context, reference, None)))
        if outcome is not None:
            print(f"general_pi_format_correction_state={outcome['general_pi_format_correction_state']}")
            print(outcome["message"])
            return {"plan": reference, "oracle": oracle, "next": None, **outcome}
    questions = oracle.get("open_owner_questions", [])
    for question in questions:
        print(f"{question['id']}: {question['text']}")
    if questions:
        next_step = "planveyor sibling answer"
    elif oracle.get("route_guard_triggered"):
        next_step = str(oracle.get("route_guard_reason", "Oracle route guard blocked"))
    elif oracle["status_norm"] == "architect initial draft":
        next_step = "planveyor sibling run"
    elif oracle["status_norm"] in {"done", "superseded", "architect arch review"}:
        next_step = "planveyor sibling close"
    else:
        next_step = "planveyor sibling run"
    print(f"Следующий шаг: {next_step}")
    return {"plan": reference, "oracle": oracle, "next": next_step}


def init_identity(context: Context, name: str | None, email: str | None) -> tuple[str, str]:
    if (name is None) != (email is None):
        context.fail("Задайте --author-name и --author-email вместе.")
    if name is None:
        def effective(key: str) -> str:
            env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
            for scope in ("--global", "--system"):
                done = subprocess.run(["git", "config", scope, "--get", key],
                                      text=True, capture_output=True, env=env, check=False)
                if done.returncode not in {0, 1}:
                    context.fail("Git не смог прочитать identity; исправьте config или задайте имя и email.")
                if done.returncode == 0:
                    return done.stdout.rstrip("\n")
            return ""
        name, email = effective("user.name"), effective("user.email")
        if not name or not email:
            if not sys.stdin.isatty():
                context.fail("Git identity не настроена. Задайте --author-name и --author-email.")
            try:
                name = input("Имя для коммитов sibling: ")
                email = input("Email для коммитов sibling: ")
            except EOFError:
                context.fail("Identity не введена; sibling не создан.")
    try:
        identity = consumer_contract.init_identity(name, email)
    except consumer_contract.ContractError as exc:
        context.fail(str(exc))
    if identity == (consumer_contract.INIT_AUTHOR_NAME, consumer_contract.INIT_AUTHOR_EMAIL):
        context.fail("Укажите свою Git identity вместо служебной identity initializer.")
    return identity


def handle_init(context: Context, args) -> dict:
    name, email = init_identity(context, args.author_name, args.author_email)
    target = Path(args.target)
    if not target.is_absolute():
        target = context.invocation / target
    try:
        target = consumer_contract.canonical_external(os.fspath(target), context.runtime, must_exist=False)
    except consumer_contract.ContractError as exc:
        context.fail(str(exc))
    commit = context.git("rev-parse", "--verify", "HEAD^{commit}", root=context.runtime).stdout.strip()
    if context.git("status", "--porcelain=v1", "--untracked-files=all", root=context.runtime).stdout:
        context.fail("Выбранный runtime содержит незакоммиченные изменения; используйте clean runtime.")
    print(f"Git identity: {name} <{email}>")
    result = context.json_call("planveyor_consumer_init", os.fspath(target), "--source-commit", commit,
                               "--author-name", name, "--author-email", email, "--save-identity",
                               project=context.runtime)
    context.json_call("planveyor_consumer_doctor", project=target)
    print(f"Sibling создан: {target}\nОткройте его в рабочем чате и поручите $planveyor-plan-draft создать и выбрать план адаптации.")
    return result


def atomic_write(path: Path, body: bytes) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".planveyor-answer-", dir=path.parent)
    try:
        if path.exists():
            os.fchmod(descriptor, path.stat().st_mode & 0o777)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def owner_idle(context: Context) -> None:
    if os.path.lexists(context.project / ".planveyor.owner_answers.custody"):
        context.fail("Owner custody busy/retained; данные сохранены. Требуется отдельный операторский разбор; автоматическая очистка запрещена.")


@contextmanager
def owner_operation(context: Context):
    """An exclusive namespace; every failed operation retains even an empty guard."""
    guard = context.project / ".planveyor.owner_answers.custody"
    try:
        guard.mkdir(mode=0o700)
    except FileExistsError:
        owner_idle(context)
        raise
    metadata = guard.lstat()
    if not stat.S_ISDIR(metadata.st_mode) or stat.S_IMODE(metadata.st_mode) != 0o700:
        context.fail("Owner custody guard имеет неподходящий тип/mode; сохранён.")
    yield guard
    if guard.lstat().st_ino != metadata.st_ino or guard.lstat().st_dev != metadata.st_dev:
        context.fail("Owner custody guard подменён; сохранён.")
    guard.rmdir()  # Only the operation's empty private directory, on success.


def owner_raw(context: Context, path: Path, *, observe: bool = True):
    if observe:
        owner_idle(context)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        if observe:
            owner_idle(context)
        return None
    with os.fdopen(descriptor, "rb") as handle:
        metadata = os.fstat(handle.fileno())
        if not stat.S_ISREG(metadata.st_mode):
            context.fail("Pending Owner ответ не является regular file; сохранён.")
        raw = handle.read()
        after = os.fstat(handle.fileno())
    identity = lambda value: [value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns, value.st_ctime_ns]
    if identity(metadata) != identity(after) or identity(after) != identity(path.lstat()):
        context.fail("Pending Owner объект изменился при чтении; сохранён.")
    if observe:
        owner_idle(context)
    return raw, identity(after)


def owner_claim(context: Context, guard: Path, snapshot: dict, verify=None) -> None:
    """Claim a name, verify the captured inode, and unlink only private custody."""
    public = context.project / ".planveyor.owner_answers"
    private = guard / "payload"
    try:
        context.before_effect()
        if verify is not None and not verify():
            context.fail("Canonical Owner результат изменился; custody guard сохранён.")
        os.rename(public, private)
        claimed = owner_raw(context, private, observe=False)
        if (claimed is None or claimed[1][:2] != snapshot["identity"][:2]
                or hashlib.sha256(claimed[0]).hexdigest() != snapshot["sha256"]):
            context.fail("Claimed Owner объект подменён/изменён; custody сохранён.")
        if verify is not None and not verify():
            context.fail("Canonical Owner результат изменился после claim; custody сохранён.")
        if os.path.lexists(public):
            context.fail("Новый public Owner объект после claim; public/custody сохранены.")
        final = owner_raw(context, private, observe=False)
        if final is None or final[1][:2] != claimed[1][:2] or final[0] != claimed[0]:
            context.fail("Private Owner объект изменился; custody сохранён.")
        private.unlink()
    except BaseException:
        # Never unlink a private entry on a failure path, even after restoring a
        # public hard link: another actor can replace that name immediately.
        try:
            if stat.S_ISREG(private.lstat().st_mode):
                os.link(private, public, follow_symlinks=False)
        except OSError:
            pass  # EEXIST/unsupported restore retain both the private data and guard.
        raise


def owner_legacy_for(context: Context, role: str, reference: str, mode: str) -> str:
    path = context.project / ".planveyor.owner_answers"
    captured = owner_raw(context, path)
    if captured is None:
        return ""
    raw, identity = captured
    lines = raw.decode("utf-8").splitlines()
    fields = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip():
            continue
        if line.startswith(("TO=", "PLAN_PATH=")):
            key, value = line.split("=", 1)
            fields[key] = "".join(value.split()).split("#", 1)[0]
        elif line == "---":
            break
        else:
            index -= 1
            break
    if fields.get("TO") != role or fields.get("PLAN_PATH", reference) != reference:
        print("Pending Owner answers: role/plan mismatch; сохранены.", file=sys.stderr)
        return ""
    body = "\n".join(lines[index:])
    owner_idle(context)
    if body.strip() and mode == "consume":
        with owner_operation(context) as guard:
            owner_claim(context, guard, {"identity": identity, "sha256": hashlib.sha256(raw).hexdigest()})
    return body


def owner_clear(context: Context) -> None:
    path = context.project / ".planveyor.owner_answers"
    captured = owner_raw(context, path)
    if captured is None:
        return
    raw, identity = captured
    with owner_operation(context) as guard:
        owner_claim(context, guard, {"identity": identity, "sha256": hashlib.sha256(raw).hexdigest()})


def owner_rewrite(context: Context, old: str, new: str) -> None:
    """The existing promotion updates only its matching header, under the guard."""
    path = context.project / ".planveyor.owner_answers"
    captured = owner_raw(context, path)
    if captured is None:
        return
    raw, identity = captured
    lines = raw.decode("utf-8").splitlines()
    old_values = {old, os.fspath(context.project / old)}
    updated = "\n".join("PLAN_PATH=" + new if line.startswith("PLAN_PATH=") and line[10:].strip() in old_values else line
                        for line in lines) + "\n"
    if updated.encode() == raw:
        return
    with owner_operation(context):
        context.before_effect()
        descriptor = os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "r+b") as handle:
            metadata = os.fstat(handle.fileno())
            if not stat.S_ISREG(metadata.st_mode) or [metadata.st_dev, metadata.st_ino] != identity[:2] or handle.read() != raw:
                context.fail("Pending Owner объект изменился перед promotion rewrite; сохранён.")
            handle.seek(0)
            handle.write(updated.encode())
            handle.truncate()
            handle.flush()
            os.fsync(handle.fileno())


def owner_payload(context: Context, reference: str, body: str) -> Path:
    owner_idle(context)
    payload = context.project / ".planveyor.owner_answers"
    if payload.exists() or payload.is_symlink():
        context.fail("Уже есть ожидающий Owner payload. Завершите соответствующий ход роли; существующие ответы сохранены.")
    return payload


def answer_binding(context: Context, reference: str, text: str,
                   question_id: str | None) -> dict:
    """Bind delivery to a canonical question, never to a guessed current QID."""
    events, issues = plan_status_oracle.owner_qna_events_and_issues(text)
    if issues:
        context.fail("Canonical Q&A повреждён; pending ответ сохранён.")
    decision = (plan_status_oracle.strict_plan_meta_json(text).plan_meta or {}).get("machine_authority_decision")
    confirmation = decision.get("owner_confirmation", {}) if isinstance(decision, dict) else {}
    reserved = bool(question_id) and isinstance(confirmation, dict) and confirmation.get("question_ref") == question_id
    if question_id:
        history = [event for event in events if event.qid == question_id]
        origins = [index for index, event in enumerate(history) if event.state == "open" and event.owner_scoped]
        if not origins or (origins[-1] > 0 and history[origins[-1] - 1].state == "open"):
            context.fail("Привязка Owner вопроса отсутствует или неоднозначна; pending ответ сохранён.")
        origin = history[origins[-1]]
        from plan_lint import _semantic_masked_markdown_lines
        if _semantic_masked_markdown_lines(text.splitlines())[origin.line_no - 1]:
            context.fail("Owner вопрос находится в fenced example; pending ответ не создан.")
        source = origin.text
    else:
        lines = text.splitlines()
        headings = plan_status_oracle._machine_authority_top_level_heading_indices(lines)
        starts = [index for index in headings if lines[index] == "## Как я понял задачу"]
        if len(starts) != 1:
            context.fail("Текущее резюме Architect неоднозначно.")
        start = starts[0] + 1
        end = next((index for index in headings if index >= start), len(lines))
        source = "\n".join(lines[start:end]).strip()
        if not source:
            context.fail("Текущее резюме Architect пусто.")
    return {"kind": "question" if question_id else "summary", "question_id": question_id,
            "source": source, "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
            "authority_sha256": plan_status_oracle.machine_authority_decision_sha256(decision) if reserved else None}


def owner_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate Owner JSON key")
        result[key] = value
    return result


def write_owner_payload(context: Context, reference: str, role: str, body: str,
                        binding: dict | None = None) -> None:
    if not body.strip() or "\x00" in body:
        context.fail("Пустой Owner ответ; pending не изменён.")
    path = owner_payload(context, reference, body)
    headers = f"TO={role}\nPLAN_PATH={reference}\n"
    if binding is not None:
        headers += "PROJECT_ROOT=" + os.fspath(context.project.resolve()) + "\n"
        headers += "BINDING_JSON=" + json.dumps(binding, ensure_ascii=True, separators=(",", ":")) + "\n"
    with owner_operation(context):
        context.before_effect()
        if binding is not None:
            current_text = (context.project / context.literal_plan(reference)).read_text(encoding="utf-8")
            if answer_binding(context, reference, current_text, binding["question_id"]) != binding:
                context.fail("Plan/question изменился перед сохранением; pending не создан.")
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write((headers + "---\n" + body.rstrip("\n") + "\n").encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())


def pending_snapshot(context: Context, reference: str, role: str) -> dict | None:
    captured = owner_raw(context, context.project / ".planveyor.owner_answers")
    if captured is None:
        return None
    raw, identity = captured
    try:
        header, body = raw.decode("utf-8").split("\n---\n", 1)
        fields = {}
        for line in header.splitlines():
            key, value = line.split("=", 1)
            if key in fields or key not in {"TO", "PLAN_PATH", "PROJECT_ROOT", "BINDING_JSON"} or not value:
                raise ValueError("duplicate/unknown/empty header")
            fields[key] = value
        if fields.get("TO") != role or fields.get("PLAN_PATH") != reference or not body.strip() or "\x00" in body:
            raise ValueError("role/plan/body mismatch")
        if role == "architect":
            if fields.get("PROJECT_ROOT") != os.fspath(context.project.resolve()):
                raise ValueError("unbound legacy/project mismatch")
            binding = json.loads(fields["BINDING_JSON"], object_pairs_hook=owner_json_object)
            if set(binding) != {"kind", "question_id", "source", "source_sha256", "authority_sha256"}:
                raise ValueError("binding shape")
            text = (context.project / context.literal_plan(reference)).read_text(encoding="utf-8")
            current = answer_binding(context, reference, text, binding["question_id"])
            if current != binding:
                # A summary may have been revised only after canonical application.
                if binding["kind"] != "summary" or not canonical_answer_applied(context, reference, binding, body):
                    raise ValueError("stale binding")
        else:
            binding = None
    except (ValueError, KeyError, TypeError, UnicodeDecodeError):
        context.fail("Pending Owner envelope повреждён, чужой или не имеет проверяемой привязки; сохранён.")
    owner_idle(context)
    return {"identity": identity, "sha256": hashlib.sha256(raw).hexdigest(),
            "role": role, "plan": reference, "binding": binding, "body": body.rstrip("\n")}


def manager_owner_snapshot(context: Context, reference: str) -> dict | None:
    """Leave ordinary role-addressed input to its existing consumer."""
    captured = owner_raw(context, context.project / ".planveyor.owner_answers")
    if captured is None:
        return None
    header = captured[0].decode("utf-8").split("\n---\n", 1)[0]
    recipients = [line[3:].strip().split("#", 1)[0].strip()
                  for line in header.splitlines() if line.startswith("TO=")]
    if len(recipients) == 1 and recipients[0] in {"coder", "planner", "reviewer"}:
        owner_idle(context)
        return None
    return pending_snapshot(context, reference, "architect")


def canonical_answer_applied(context: Context, reference: str, binding: dict, body: str) -> bool:
    text = (context.project / context.literal_plan(reference)).read_text(encoding="utf-8")
    state, _, questions, issues = plan_status_oracle.owner_qna_readback(text)
    if issues or state == "blocked":
        return False
    qid = binding["question_id"]
    if qid and any(question.qid == qid for question in questions):
        return False
    lines = text.splitlines()
    qna, _ = plan_status_oracle._owner_qna_section_lines(text)
    events, _ = plan_status_oracle.owner_qna_events_and_issues(text)
    canonical_closed = {event.line_no for event in events if event.state == "closed"}
    origin_line = 0
    if qid:
        latest = plan_status_oracle.latest_owner_qna_events(events).get(qid)
        origins = [event for event in events if event.qid == qid and event.text == binding["source"]]
        if latest is None or latest.state != "closed" or len(origins) != 1:
            return False
        origin_line = origins[0].line_no
    answers = []
    for line_no, line in qna:
        if not re.search(r"\(Owner(?:\s*->\s*Architect)?\s*,", line, re.I):
            continue
        if qid:
            if line_no <= origin_line or line_no not in canonical_closed or plan_status_oracle._owner_qna_id(line) != qid:
                continue
        elif (not plan_status_oracle.OWNER_QNA_CARRIER_RE.search(line)
              or "summary_sha256=" + binding["source_sha256"] not in line):
            continue
        answer = line.split(" A: ", 1)[1] if " A: " in line else ""
        quoted = []
        for following in lines[line_no:]:
            if following.startswith("  > "):
                quoted.append(following[4:])
            elif following.strip():
                break
        answers.append("\n".join(quoted) if quoted else answer)
    if answers.count(body.rstrip("\n")) != 1:
        return False
    if binding["authority_sha256"] is not None:
        oracle = context.json_call("planveyor_plan_status_oracle", "--json", reference)
        return (oracle.get("machine_authority_decision_state") == "frozen_confirmed"
                and oracle.get("machine_authority_decision_carrier_sha256") == binding["authority_sha256"])
    return True


def acknowledge_owner_payload(context: Context, reference: str, role: str, snapshot: dict) -> None:
    owner_idle(context)
    if not isinstance(snapshot, dict) or snapshot.get("role") != role or snapshot.get("plan") != reference or role != "architect":
        context.fail("Pending acknowledgement не связан с текущим Architect/plan.")
    current = pending_snapshot(context, reference, role)
    if current is None:
        context.fail("Captured Owner объект отсутствует; completed-operation proof нет.")
    if current != snapshot:
        context.fail("Pending Owner объект подменён или изменён; новые bytes сохранены.")
    if not canonical_answer_applied(context, reference, snapshot["binding"], snapshot["body"]):
        context.fail("Canonical Owner ответ ещё не применён; pending сохранён.")
    with owner_operation(context) as guard:
        owner_claim(context, guard, snapshot,
                    lambda: canonical_answer_applied(context, reference, snapshot["binding"], snapshot["body"]))


def handle_answer(context: Context, args) -> dict:
    reference, oracle = context.plan()
    path = context.project / reference
    original = path.read_bytes()
    text = original.decode("utf-8")
    state, _, questions, issues = plan_status_oracle.owner_qna_readback(text)
    if issues or state == "blocked":
        context.fail("Canonical Q&A повреждён; ответ не сохранён.")
    from plan_lint import _semantic_masked_markdown_lines
    masked = _semantic_masked_markdown_lines(text.splitlines())
    if any(masked[question.line_no - 1] for question in questions):
        context.fail("Owner вопрос находится в fenced example; canonical ответ не сохранён.")
    actual = {question.qid: question for question in questions}
    question_id = args.question_id.upper() if args.question_id else None
    if question_id and question_id not in actual:
        context.fail("Такого открытого Owner вопроса нет; ответ не сохранён.")
    if question_id is None and len(actual) > 1:
        for question in questions:
            print(f"{question.qid}: {question.text}")
        context.fail("Выберите фактический вопрос: planveyor sibling answer QID.")
    if question_id is None and len(actual) == 1:
        question_id = next(iter(actual))
    if question_id:
        print(actual[question_id].text)
    elif oracle["status_norm"] == "architect initial draft":
        sections = plan_status_oracle._machine_authority_top_level_heading_indices(text.splitlines())
        lines = text.splitlines()
        summaries = [index for index in sections if lines[index] == "## Как я понял задачу"]
        if len(summaries) != 1:
            context.fail("Открытого вопроса нет и текущий итог Architect не найден. Запустите sibling run.")
        start = summaries[0] + 1
        end = next((index for index in sections if index >= start), len(lines))
        summary = "\n".join(lines[start:end]).strip()
        if not summary:
            context.fail("Architect ещё не записал итог задачи. Запустите sibling run.")
        print("Текущий итог Architect:\n" + summary + "\nВведите своё решение для следующего хода Architect.")
    else:
        context.fail("Открытых Owner вопросов нет.")
    if args.text is None:
        if sys.stdin.isatty():
            print("Введите ответ; закончите Ctrl-D:", file=sys.stderr)
        answer = sys.stdin.read()
    else:
        answer = args.text
    if not answer.strip() or "\x00" in answer:
        context.fail("Пустой ответ/EOF; plan не изменён.")
    # Authority decisions stay Architect-owned. Deliver the actual human text
    # without writing confirmation/digest fields or closing their reserved QID.
    meta = plan_status_oracle.strict_plan_meta_json(text).plan_meta or {}
    decision = meta.get("machine_authority_decision")
    confirmation = decision.get("owner_confirmation", {}) if isinstance(decision, dict) else {}
    authority_question = isinstance(confirmation, dict) and confirmation.get("question_ref") == question_id
    use_payload = question_id is None or authority_question or oracle["status_norm"] == "architect initial draft"
    payload = owner_payload(context, reference, answer) if use_payload else None
    updated = original
    if question_id and not use_payload:
        lines = text.splitlines(keepends=True)
        indices = plan_status_oracle._machine_authority_top_level_heading_indices(text.splitlines())
        starts = [index for index in indices if plan_status_oracle.OWNER_QNA_SECTION_HEADING_RE.fullmatch(lines[index].rstrip("\r\n"))]
        if len(starts) != 1:
            context.fail("Canonical Q&A section неоднозначен.")
        end = next((index for index in indices if index > starts[0]), len(lines))
        timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
        entry = f"\n- [{timestamp}] (Owner, id={question_id}, status=closed)\n"
        entry += "".join(f"  > {line}\n" for line in answer.splitlines())
        lines.insert(end, entry + "\n")
        updated = "".join(lines).encode("utf-8")
        after_state, _, after_questions, after_issues = plan_status_oracle.owner_qna_readback(updated.decode("utf-8"))
        if after_state == "blocked" or after_issues or any(question.qid == question_id for question in after_questions):
            context.fail("Ответ не прошёл canonical Q&A validation; plan не изменён.")
    context.plan(reference)
    context.before_effect()
    if path.read_bytes() != original:
        context.fail("Plan изменился во время ввода; повторите answer для текущего вопроса.")
    try:
        if updated != original:
            atomic_write(path, updated)
        if payload is not None:
            write_owner_payload(context, reference, "architect", answer,
                                answer_binding(context, reference, text, question_id))
        _, after = context.plan(reference)
    except Exception:
        if updated != original and path.read_bytes() == updated:
            atomic_write(path, original)
        raise
    print("Ответ сохранён. Следующий шаг: planveyor sibling run")
    return {"plan": reference, "question_id": question_id, "owner_qna_readback_state": after.get("owner_qna_readback_state"), "native_payload": use_payload}


def handle_upgrade(context: Context, args) -> dict:
    context.require_project()
    if context.invocation == context.project or context.project in context.invocation.parents:
        context.fail("Выйдите из sibling перед upgrade и вызовите planveyor --project PATH sibling upgrade; затем откройте его заново.")
    if context.git("status", "--porcelain=v1", "--untracked-files=all", root=context.runtime).stdout:
        context.fail("Выбранный runtime содержит незакоммиченные изменения; используйте clean runtime.")
    commit = context.git("rev-parse", "--verify", "HEAD^{commit}", root=context.runtime).stdout.strip()
    print("Обновление использует выбранный runtime; existing upgrade сохранит backup и создаст план адаптации.")
    arguments = ["--source-commit", commit]
    if args.accept_candidate:
        arguments.append("--accept-candidate")
    result = context.json_call("planveyor_contract_upgrade", *arguments)
    if result.get("state") != "updated_pending_adaptation" or not isinstance(result.get("plan"), str):
        context.fail("Upgrade не подтвердил adaptation plan.")
    reference, oracle = context.plan(result["plan"])
    context.call("planveyor_plan_set", reference)
    print(f"Backup: {result.get('backup')}\nКонтракт обновлён; адаптация ещё открыта.")
    show_plan(reference, oracle)
    return result


def session_check(context: Context, role: str, sid: str) -> str:
    from contract_authority_bridge import BridgeError, _receipt_validate
    from contract_authority_snapshot import parse_context_envelope
    compact = os.environ.get("_PLANVEYOR_AUTHORITY_CONTEXT_V1", "")
    expected = parse_context_envelope(compact)
    args = argparse.Namespace(project_root=os.fspath(context.project), session_key=role,
                              sid=sid, mode=expected["state"], context=compact)
    try:
        _receipt_validate(args)
    except BridgeError as exc:
        if exc.code == "receipt_missing":
            return "init"
        if exc.code != "receipt_authority_mismatch":
            context.fail(str(exc))
        receipt = context.project / ".planveyor.init_runs/by_sid" / sid / "meta.json"
        authority = json.loads(receipt.read_text(encoding="utf-8"))["authority_context"]
        previous = parse_context_envelope(json.dumps(authority))
        if (previous.get("project_root") != expected.get("project_root")
                or previous.get("runtime_pin", {}).get("runtime_root") != expected.get("runtime_pin", {}).get("runtime_root")):
            context.fail("Receipt принадлежит другому project/runtime; сессия не заменена.")
        return "init"
    return "ready"


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(prog="planveyor sibling", description="Обычный цикл sibling: init → plan → run → answer → run → close → ready.")
    cli.add_argument("--runtime-root", required=True, help=argparse.SUPPRESS)
    cli.add_argument("--project-root", required=True, help=argparse.SUPPRESS)
    cli.add_argument("--invocation-root", help=argparse.SUPPRESS)
    actions = cli.add_subparsers(dest="action", required=True)
    create = actions.add_parser("init", help="создать sibling с вашей Git identity")
    create.add_argument("target")
    create.add_argument("--author-name")
    create.add_argument("--author-email")
    select = actions.add_parser("plan", help="выбрать или показать текущий plan")
    select.add_argument("plan", nargs="?")
    actions.add_parser("architect", help="обсудить текущий plan с Architect")
    answer = actions.add_parser("answer", help="сохранить фактический Owner ответ")
    answer.add_argument("question_id", nargs="?")
    answer.add_argument("--text", help="ваш ответ; без параметра читается stdin")
    run = actions.add_parser("run", help="один ход Manager; human_explicit, закрытие через close --commit")
    run.add_argument("--followups-capture-cycle-id", dest="cycle", help="явный existing cycle при восстановлении")
    actions.add_parser("tui", help="открыть native Manager TUI; native_existing для текущего plan",
                       description="Native Manager TUI с COMMIT_POLICY=native_existing; текущий plan выбирается через sibling plan.")
    close = actions.add_parser("close", help="показать точный набор или явно коммитить его")
    close.add_argument("--commit", action="store_true")
    close.add_argument("--message")
    close.add_argument("--cycle", help="existing capture cycle при неоднозначном readback")
    ready = actions.add_parser("ready", help="прочитать реальную готовность текущего sibling")
    ready.add_argument("--cycle", help="existing capture cycle при неоднозначном readback")
    upgrade = actions.add_parser("upgrade", help="обновить из выбранного runtime")
    upgrade.add_argument("--accept-candidate", action="store_true")
    return cli


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    cli = parser()
    # Finite adapters provide admission readbacks and guarded Owner delivery.
    internal = None
    if "--internal" in arguments:
        index = arguments.index("--internal")
        internal = arguments[index + 1:]
        arguments = arguments[:index] + ["plan"]
    args = cli.parse_args(arguments)
    context = Context(Path(args.runtime_root), Path(args.project_root),
                      Path(args.invocation_root) if args.invocation_root else None)
    try:
        if internal is not None:
            if not internal:
                context.fail("Недопустимый внутренний adapter.")
            if internal[0] == "owner-idle" and len(internal) == 1:
                owner_idle(context)
                return 0
            if internal[0] == "owner-clear" and len(internal) == 1:
                owner_clear(context)
                return 0
            if internal[0] == "owner-rewrite" and len(internal) == 3:
                owner_rewrite(context, internal[1], internal[2])
                return 0
            if internal[0] == "owner-for" and len(internal) == 4:
                if internal[1] not in {"coder", "planner", "reviewer"} or internal[3] not in {"peek", "consume"}:
                    context.fail("Недопустимый Owner consumer.")
                print(owner_legacy_for(context, internal[1], internal[2], internal[3]), end="")
                return 0
            if internal[0] == "owner-manager-read" and len(internal) == 2:
                snapshot = manager_owner_snapshot(context, context.literal_plan(internal[1]))
                if snapshot is not None:
                    print(base64.b64encode(json.dumps(snapshot, ensure_ascii=True).encode()).decode())
                return 0
            if internal[0] in {"owner-read", "owner-ack", "owner-set"}:
                operation = internal[0]
                if len(internal) != (4 if operation == "owner-ack" else 3):
                    context.fail("Недопустимый Owner adapter.")
                role, reference = internal[1:3]
                if role not in {"architect", "planner", "coder", "reviewer"}:
                    context.fail("Недопустимый Owner адресат.")
                reference = context.literal_plan(reference)
                if operation == "owner-set":
                    text = (context.project / reference).read_text(encoding="utf-8")
                    binding = None
                    if role == "architect":
                        state, _, questions, issues = plan_status_oracle.owner_qna_readback(text)
                        if issues or len(questions) > 1:
                            context.fail("Используйте sibling answer QID для однозначного Owner ответа.")
                        binding = answer_binding(context, reference, text, questions[0].qid if questions else None)
                    write_owner_payload(context, reference, role, sys.stdin.read(), binding)
                elif operation == "owner-read":
                    snapshot = pending_snapshot(context, reference, role)
                    if snapshot is not None:
                        print(base64.b64encode(json.dumps(snapshot, ensure_ascii=True).encode()).decode())
                else:
                    snapshot = json.loads(base64.b64decode(internal[3], validate=True), object_pairs_hook=owner_json_object)
                    acknowledge_owner_payload(context, reference, role, snapshot)
                return 0
            if internal[0] == "session-check" and len(internal) == 3 and internal[1] in {"architect", "manager"}:
                print(session_check(context, internal[1], internal[2]))
                return 0
            if internal[0] == "admit-done" and len(internal) == 2:
                from sibling_closeout import _strict, validate_done_admission
                reference, oracle = context.plan(internal[1])
                if oracle["status_norm"] != "architect arch review":
                    context.fail("Переход Done требует текущий Arch review.")
                validate_done_admission(context, reference, oracle)
                preflight = _strict(context, reference)
                if preflight.get("closeout_state") != "commit_ready":
                    context.fail("Строгий preflight не разрешает переход Done.")
                return 0
            context.fail("Недопустимый внутренний adapter.")
        if args.action == "init":
            handle_init(context, args)
        elif args.action == "plan":
            reference, oracle = context.plan(args.plan)
            if args.plan is not None:
                context.call("planveyor_plan_set", reference)
            show_plan(reference, oracle, context)
        elif args.action == "answer":
            handle_answer(context, args)
        elif args.action == "upgrade":
            handle_upgrade(context, args)
        elif args.action in {"architect", "run", "tui"}:
            # Executed by the shell adapter after this validation-only entry.
            reference, oracle = context.plan()
            if args.action == "tui":
                oracle = context.json_call("planveyor_plan_status_oracle", "--json",
                                           "--manager-mode", "manager-collab", reference)
                if oracle.get("manager_mode_admitted") is not True:
                    context.fail("Текущий plan не допускает manager-collab.")
                if (oracle.get("owner_qna_readback_state") != "clean"
                        and not (oracle.get("owner_qna_readback_state") == "open"
                                 and oracle.get("status_norm") == "architect initial draft")):
                    context.fail("Сначала завершите canonical Owner Q&A текущего plan.")
            if args.action == "architect" and oracle["status_norm"] not in {
                "architect initial draft", "architect draft", "ready for architect response",
                "architect response", "ready for arch review", "architect arch review",
            }:
                context.fail("Текущий status не принадлежит Architect; используйте planveyor sibling run.")
            print(reference if args.action in {"run", "tui"} else oracle["status_norm"])
        else:
            from sibling_closeout import handle_close, handle_ready
            result = handle_close(context, args) if args.action == "close" else handle_ready(context, args)
            if result is not None:
                if result.get("general_pi_format_correction_state"):
                    print("general_pi_format_correction_state=" + result["general_pi_format_correction_state"])
                if result.get("message"):
                    print(result["message"])
                for reference in result.get("paths", []):
                    print(f"  {reference}")
                if result.get("commit_message"):
                    print("Сообщение коммита: " + result["commit_message"])
        return 0
    except ContractAuthorityError as exc:
        print(f"planveyor sibling: {exc.reason_code}: {exc}", file=sys.stderr)
        return 3
    except (RunbookError, consumer_contract.ContractError, OSError, ValueError) as exc:
        print(f"planveyor sibling: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
