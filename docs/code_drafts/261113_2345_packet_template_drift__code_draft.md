# Code draft: шаблоны пакетов совпадают со своим генератором и проверкой

**Date:** 2026-11-14 01:56 +0300
**Cluster:** workflow
**Related plan:** `docs/plans/261113_2345_packet_template_drift.md`
**Author role:** Planner
**Status:** draft

## Meta (machine-readable JSON)
```json
{
  "code_draft_meta": {
    "plan": "docs/plans/261113_2345_packet_template_drift.md",
    "cluster": "workflow",
    "targets": [
      {
        "path": "docs/rollout_packets/_template.md",
        "kind": "doc"
      },
      {
        "path": "docs/upstream_packets/_template.md",
        "kind": "doc"
      },
      {
        "path": "copier_template/docs/rollout_packets/_template.md",
        "kind": "doc"
      },
      {
        "path": "copier_template/docs/upstream_packets/_template.md",
        "kind": "doc"
      },
      {
        "path": "scripts/test_rollout_packet.py",
        "kind": "py"
      },
      {
        "path": "scripts/test_upstream_request.py",
        "kind": "py"
      },
      {
        "path": "scripts/test_sibling_contract_docs.py",
        "kind": "py"
      },
      {
        "path": "docs/contract_notices/261113_2345_packet_template_drift.json",
        "kind": "json"
      }
    ],
    "deleted_paths": [],
    "machine_authority_decision_ref": {
      "applicability": "not_applicable",
      "reason_code": "docs_or_tests_only",
      "carrier_sha256": "0269d242a243594c5a7f9e4d113e857cd49dcb6bbe5fe6f23cef2e2213119f54"
    }
  }
}
```

## Provenance / session context
- Source plan provenance: `PLAN_PATH` сохраняет manual-owner origin; этот draft создан отдельно по helper current context.
- Relation: `created-here`
- Thread ID: `01a1d211-9566-7642-acd5-846e47d643f9`
- Parent thread ID: `N/A (why=not exposed by env, wrapper receipts, or session stats)`
- Session SID: `N/A (why=.planveyor.session.planner is missing or empty)`
- Launch surface: `unknown (why=no env, wrapper receipt, or session stats origin identified the launch surface)`
- Captured from: `env`
- Captured at: `2026-11-13T21:28:33Z`

Источник создания — external `planveyor_plan_provenance_context --section code-draft --session-key planner`; исходный carrier сохранён выше. Текущее repo-backed continuation readback того же helper: relation=continued-here, thread=01a1d211-9566-7642-acd5-846e47d643f9, captured_from=env, captured_at=2026-11-13T22:50:30Z; parent/SID/launch по-прежнему неизвестны с теми же причинами. Audit context не выбирает status/route. После Architect A-Q1 обновлён только derived N-A ref по validated oracle run `55874378-0b29-4f20-b70c-157b6c21b90f`; semantic core Architect не копируется и не меняется.

## Purpose
Дать Coder/Reviewer текущий contract F58 после A-Q1: восемь exact targets, сохранённые real-template tests/old-current replay, narrow scanner repair с top-level positive/negative guards и обязательный fresh contextual proof. Семифайловый WIP уже реализован; его recorded RED/GREEN/replay остаются историческим bounded evidence. Scanner ещё не исправлен, новый whole acceptance и independent review не выполнены. Этот draft заменяет прежний executable contract in-place, без восстановления старых source bytes.

## Reviewability preflight receipt
- `proof-path class`: `standard primitives` — existing unittest/CLI, Git read-only blob read и `unittest.mock`; нового helper/support file нет.
- `mandatory primary lane`: `test_rollout_packet.RolloutPacketCliTests.test_create_dry_run_real_template_fills_related_source_docs` и `test_upstream_request.UpstreamRequestCliTests.test_filled_real_template_passes_lint`. Оба читают настоящие template bytes через existing module `REPO_ROOT`, вызывают current immutable production SCRIPT и используют одни positive assertions на old/current bytes. Первоначальный test-only RED записан в plan Evidence от 00:58; повторять implementation или restore не требуется. После scanner correction оба methods и replay ниже выполняются заново.
- `mandatory non-primary carrier / contextual lane`: scanner test-only RED/GREEN по отдельному contract ниже, затем два existing rollout-template readers, strict upstream context/meta guard, `SiblingContractDocsTest` parity + пять delivered scanners + два existing guard methods, existing `DocLintBasicHygieneTests` selector, explicit hygiene четырёх templates, два existing notice selectors, fast/full manifest discovery/composition. Точные commands — plan `## Commands`; обязательная scanner lane не исключается даже при primary GREEN.
- `exact helper path + support files`: production `scripts/rollout_packet.py::_render_packet/create --dry-run` и `scripts/upstream_request.py::_validate_request/lint`; existing `_write_file/_run` в двух packet test-модулях и `_root` upstream; scanner consumer `scripts/test_sibling_contract_docs.py::test_delivered_docs_reference_only_delivered_or_explicit_engine_paths` и два guard methods — единственный новый mutable harness path. `scripts/test_doc_lint.py`, `scripts/test_consumer_contract.py`, `scripts/consumer_contract.py`, `scripts/run_test_shard.py`, `scripts/test_shards.json` read-only. Изменяются только восемь metadata targets.
- `dependent tests / dependent docs / known consumer paths`: `_TEMPLATE_PATHS` в `scripts/contract_authority_context.py`, две Copier-пары, `docs/guides/stack-sibling.md::Propose a change to Planveyor`, delivery canon `docs/playbooks/docs_architecture.md` / `docs/contract_notices/README.md`, source-local upstream `lint/import` и notice reader `validate_notice/notices`. Generic mirror policy не объявляет hidden sibling target. Нет фактического source import/ACK/live sibling delivery.
- `preconditions / seed-discovery`: physical current Self-Planveyor checkout, prepared launch `PYBIN` Python 3.12; выбранный bin в trusted PATH. Control/oracle/bundle — external facade с текущим project; tests/source lint — current-checkout `"$PYBIN" -B scripts/...`. Все наши fixtures/old blobs/raw logs только под `.tmp/f58-packet-template-proof/`; source test group получает command-scoped project-local TMPDIR. Helper/global runtime temp policy не меняется. Данные, сеть, listener/provider/session/login не нужны.
- `reroute rule`: необходимость production helper/validator/schema/manifest edit, нового mutable target, weakened strict check или реального sibling доступа возвращается Architect до widening. Existing declared acceptance RED после реализации — owning fix loop; parity/composition не перекрывают его.
- `perceptual truth-source split`: `structural/repo-backed carrier preferred; screenshot OCR/template matching/pixel search = debug-only; built-in LLM image reading over captured canonical artifact = bounded fallback; repeated image-based fallback => helper gap/follow-up`

- Retention: `.tmp/f58-packet-template-proof/` — transient local sanity only. Durable summary actual RED/GREEN, baseline selector, failure reasons и contextual outputs — plan Evidence; independent exact proof — единственный review host ниже. Контрастный replay runner rc0 означает OLD=два ожидаемых фактических FAIL и CURRENT=два PASS, не GREEN старого шаблона.
- Stateful/runtime/command-surface/API/schema emitter lanes: `N/A (why=только source dry-run/lint и экземпляр существующей notice schema; новый runtime/state/field/dispatch/authority не вводится)`.
- Truth-host fixture matrix: `N/A (why=not a fan-in/readback helper with authoritative truth hosts)`.
- Golden Path execution: `N/A (why=source template proof не исполняет настоящий packet delivery/adoption lifecycle; existing round-trip tests используют isolated local fixtures)`.

## Targeted changes (by file)
- `docs/rollout_packets/_template.md`: только label `Related source documentation/code drafts` → `Related source docs/code drafts`, остальная строка без изменения.
- `copier_template/docs/rollout_packets/_template.md`: та же замена, bytes совпадают с source.
- `docs/upstream_packets/_template.md`: visible Trigger ref содержит только `docs/plans/<origin-plan>.md#...`, совпадающий с JSON placeholder; три допустимые формы ссылки одной фразой ниже блока ссылок. Coder выбирает wording, Architect принимает; форма не должна снова попасть в Trigger ref row. JSON/guards не менять.
- `copier_template/docs/upstream_packets/_template.md`: те же изменения, bytes совпадают с source.
- `scripts/test_rollout_packet.py`: сохранить уже добавленный `RolloutPacketCliTests.test_create_dry_run_real_template_fills_related_source_docs` по contract ниже.
- `scripts/test_upstream_request.py`: сохранить уже добавленный `UpstreamRequestCliTests.test_filled_real_template_passes_lint` по contract ниже.
- `scripts/test_sibling_contract_docs.py`: narrow recognition exact label-span в existing top-level scanner; расширить только два existing guard methods по fixture matrix ниже, сохранив прежние случаи и generic availability/link semantics. Новый helper/module/method ID/manifest entry не требуется.
- `docs/contract_notices/261113_2345_packet_template_drift.json`: сохранить final object existing schema из WIP. `summary` и обе corrections в `contract_changes`; `engine_changes=[]`; `sibling_actions` — отдельный local upgrade/adaptation; `checks` — rollout filled row, upstream single-value strict parity и byte equality обеих доставляемых пар. Все string items однострочные/непустые. Нет recipient/ACK/delivery verdict или schema bump.

Исторический notice stub уже заменён final object в WIP; не возвращать его и не создавать заново. Existing notice validator проверяет каждый historical blob, поэтому invalid stub никогда не stage/commit-ится. Empty engine_changes означает неизменные production algorithms, а не пустой автоматический scripts diff будущего adaptation plan.

Existing baseline surfaces: неизменные generator/validator, template membership, notice schema/readers и manifest. Оба packet methods наследуют full/s03; scanner и два существующих guard IDs уже принадлежат full/s05 и subset contracts-b, поэтому IDs/manifest не меняются. Новых файлов в этом cycle нет: final notice уже существует. `plan_meta.canon_updates` — bookkeeping пяти docs; exact writable set только восемь metadata targets. Plan/draft/review/support добавляются final helper отдельно; deletions отсутствуют.

## Rollout test contract
- Читать `(REPO_ROOT / "docs/rollout_packets/_template.md").read_text(encoding="utf-8")` и копировать bytes без подправления label в isolated root. Использовать existing `_write_file/_run`, `TemporaryDirectory`; этот source-local dry-run не требует Git init, поскольку fixture repo-root и tooling-root одинаковы. Добавить source-plan fixture `docs/plans/source.md`.
- Вызов `_run(root, "create", "consumer-fixture", "packet_template_drift", "--source-plan", "docs/plans/source.md", "--dry-run")`.
- Assertions: CLI rc0; в stdout.splitlines() ровно одна exact строка ``- Related source docs/code drafts: `N/A` ``; нет old label `Related source documentation/code drafts` и точного hint `` `docs/code_drafts/...` / `docs/reviews/...` / `N/A` ``. Дать assertion diagnostic с `Related source docs/code drafts`, чтобы old replay отличал semantic failure от harness error. No-write guard извлекает output repo-relative path из единственной служебной строки stdout `Packet path: ` и проверяет, что `root / output_path` не существует. Каталог `docs/rollout_packets` уже содержит скопированный `_template.md`; проверка отсутствия этого каталога была бы ложным FAIL и не требуется. Не запрещать все N/A или все placeholders: unrelated fields не входят в F58.

## Upstream fixture map
Уже добавленный метод читает настоящий `(REPO_ROOT / "docs/upstream_packets/_template.md")`, применяет только конечные literal substitutions ниже, пишет `docs/upstream_packets/261113_2345_consumer_fixture_packet_template.md` через existing `_write_file(self._root(), ...)` и вызывает `_run(root, "lint", packet_rel, "--json")`. `_request_text()` не использовать. Исходные null и N/A source refs сохранить; всю Trigger ref row/JSON fence не переписывать. Pointers синтетические, existence target files validator не требует.

| Token | Fixture value |
| --- | --- |
| `<TOPIC>` | `Packet template fixture` |
| `YYYY-MM-DD HH:MM ±HHMM` | `2026-11-13 23:45 +0300` |
| `<origin-repo>` | `consumer-fixture` |
| `YYMMDD_HHMM_origin_topic` | `261113_2345_consumer_fixture_packet_template` |
| `<origin-plan>` | `261113_2300_packet_template_fixture` |
| `<review>` | `261113_2300_packet_template_fixture` |
| `<file>` | `261113_2300_packet_template_fixture__process_improvements_backlog` |
| `#...` | `#problem` |
| `PI-NNN` | `PI-001` |
| `<id>` | `261113_2345_packet_template_fixture` |
| `**Status:** open \| imported \| decided \| superseded \| cancelled` | `**Status:** open` |
| `<target-observed process/helper/prompt symptom>` | `target packet template fails source lint` |
| `<shared source-side gap to evaluate in planveyor>` | `visible trigger reference differs from metadata` |
| `<bounded source-side fix or triage proposal>` | `align the shared packet template with strict validation` |

Экранирование вертикальных черт в status row таблицы относится только к Markdown; actual replacement token содержит обычные `|` без обратных слешей.

Assertions: lint rc0 с stdout+stderr diagnostic; JSON findings=[], files=[{"file": packet_rel, "status": "ok"}]. Lint не меняет input bytes и не создаёт process-improvement/import carriers. При старом template та же finite map сохраняет три visible references при одном JSON trigger_ref: old positive test обязан FAIL с `context link Trigger ref ... disagrees`. Expected-rejection-only test не заменяет этот positive acceptance contrast.

## Scanner contract / fixture matrix

Mutable owner — только `scripts/test_sibling_contract_docs.py`. В existing `test_delivered_docs_reference_only_delivered_or_explicit_engine_paths` не считать path mention только match `docs/code`, целиком принадлежащий literal prefix `- Related source docs/code drafts:` в начале строки. Не менять `DOC_PATH_MENTION_RE`, `_doc_reference_available`, Markdown-link checking, declared namespaces или Self-Planveyor policy ради GREEN. Все остальные matches, включая второе `docs/code` справа от prefix, проходят прежнюю проверку. Это контракт результата, не production-like patch.

Расширить existing positive `test_delivery_guard_keeps_delivered_patterns_optional_canon_and_engine_paths` и negative `test_delivery_guard_rejects_absent_directory_glob_and_extensionless_paths`. Сохранить все старые cases. Как в existing guards, patch `_delivered_markdown` только для одного вызова top-level scanner; fixture carrier `docs/roles/architect.md` задаёт relative-link base. Никаких Self-Planveyor markers. Каждая новая строка проходит настоящий top-level method, не отдельный regex assertion или ожидаемый False generic predicate. Positive не ловит исключение; negative обязан поймать AssertionError и проверить diagnostic именно требуемого ref/link, иначе случайный label false positive мог бы имитировать защиту RHS.

| Owner / fixture | Доступность | Ожидаемый top-level результат |
| --- | --- | --- |
| positive: ``- Related source docs/code drafts: `N/A` `` | `docs/code` отсутствует в delivered/declared set | PASS только вследствие exact label classification |
| positive: exact prefix + `` `docs/plans/_template.md` [plan](../plans/_template.md) `` | настоящий delivered template path; обычный relative link | PASS, refs и link продолжают проверяться |
| positive: standalone bare/backticked `docs/extensionless` | isolated mock delivered set содержит этот fixture path | PASS; existing `_doc_reference_available("docs/extensionless", {"docs/extensionless"})` assertion сохранить |
| positive: standalone bare/backticked `docs/code`, также `docs/code` справа от exact prefix | isolated mock delivered set содержит этот fixture path | PASS по generic availability, без blacklist этого имени |
| negative: standalone bare и backticked `docs/code` | отсутствует в delivered/declared set | AssertionError с `docs/code` |
| negative: exact prefix + bare/backticked `docs/code` справа | отсутствует в delivered/declared set | AssertionError с RHS `docs/code`; label span не скрывает второй match |
| negative: exact prefix + `` `docs/f58-missing.md` `` и отдельно `` `docs/f58-missing-extensionless` `` | оба отсутствуют в delivered/declared set | каждый вызов отвергает свой literal ref и называет его в diagnostic |
| negative: exact prefix + `[missing](../f58-missing.md)` | normalized `docs/f58-missing.md` отсутствует | AssertionError с `link ../f58-missing.md`, проверяет independent Markdown-link loop |
| negative: ``- Related source docs/code draft: `N/A` `` | near-miss prefix, `docs/code` отсутствует | AssertionError с `docs/code`; exception не распространяется на похожую метку |
| negative: exact prefix + N/A, затем новая строка `See docs/f58-missing.md` | ref отсутствует | AssertionError с ref следующей строки; ни file, ни section не пропускаются |

`docs/f58-missing*` — literal absent fixture names, не новые artifacts/targets. Negative fixtures явно проверяют отсутствие их refs в delivered/declared contract. Synthetic delivered set в двух positive cases — замкнутая test fixture доступности, не fake file/canon change для настоящего corpus: `_delivered_paths()` вне patch остаётся прежним. Не создавать `docs/code` на диске, не добавлять его в global whitelist/blacklist. Старые directory/glob/undeclared-file cases остаются top-level negative proof.

## Steps / patch sketch
1. Прочитать A-Q1, последний Architect CENSOR и текущий exact diff/notice. Сохранить уже реализованные семь targets и historical RED/GREEN/replay от 00:58–01:03; их не восстанавливать и не выдавать за новый whole acceptance. Entry oracle должен подтвердить current ref valid и отсутствие guard.
2. Изменить только два existing guard methods по scanner matrix ниже; сам scanner пока неизменен. Выполнить отдельный scanner block: actual positive exact-label FAIL и actual live-corpus FAIL из-за docs/code обязательны; negative guard должен PASS. Зафиксировать actual method/subtest accounting и diagnostics без errors/skips. Это новый test-only RED, не replay packet RED.
3. В том же existing module внести только narrow label-span recognition, не меняя generic path/link availability. Повторить тот же scanner block: все три methods PASS, failures/errors/skips=0, каждый negative case действительно поймал AssertionError с нужным missing ref. Старые negative cases не удалять.
4. Заново выполнить два packet primary methods и old/current replay ниже. Fixed baseline `433f7a1084cfd58b949dcd16bfb1764637575f67` поставляет только две template blobs, не moving HEAD и не machine-authority admission_baseline. OLD=два semantic FAIL, CURRENT=два PASS, SCRIPT current. Выполнить весь contextual/source/helper sequence из plan: 14 contextual bodies плюс 2 primary; повтор scanner внутри contextual допускается как часть fresh full bounded proof, не отдельный full-suite claim.
5. В plan Evidence записать fresh scanner RED/GREEN, packet GREEN/replay, все contextual bodies и отдельно composition/hygiene. Raw logs хранить под `.tmp/f58-packet-template-proof/`, не переписывая прежние logs. До Ready for Review весь current восьмифайловый contract GREEN, notice final; independent review — один host ниже. Stage/commit/Done принадлежат последующим owning gates, не Planner.

## Old/current replay
Copy-paste recipe после добавления методов; baseline OLD уже зафиксирован в Git, current template root — текущий checkout. Recipe создаёт только local ignored fixture directory, не restore/stash/reset источников и не новый checked-in helper. OLD результаты обязаны быть двумя настоящими unittest failures без errors/skips по своим semantic assertions; CURRENT — два PASS. Никакой положительный expected-negative test здесь не подменяет запуск positive tests.

```zsh
"$PYBIN" -B - <<'REPLAY'
import importlib, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
repo = Path.cwd().resolve()
base = repo / ".tmp/f58-packet-template-proof"
base.mkdir(parents=True, exist_ok=True)
sandbox = Path(tempfile.mkdtemp(prefix="replay-", dir=base))
fixtures = sandbox / "fixtures"
fixtures.mkdir()
old_root = sandbox / "old"
for rel in ("docs/rollout_packets/_template.md", "docs/upstream_packets/_template.md"):
    target = old_root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(subprocess.check_output(["git", "show", "433f7a1084cfd58b949dcd16bfb1764637575f67:" + rel], cwd=repo))
sys.path.insert(0, str(repo / "scripts"))
rollout = importlib.import_module("test_rollout_packet")
upstream = importlib.import_module("test_upstream_request")
assert rollout.SCRIPT == repo / "scripts/rollout_packet.py"
assert upstream.SCRIPT == repo / "scripts/upstream_request.py"
ids = ["test_rollout_packet.RolloutPacketCliTests.test_create_dry_run_real_template_fills_related_source_docs", "test_upstream_request.UpstreamRequestCliTests.test_filled_real_template_passes_lint"]
results = {}
for label, template_root in (("OLD", old_root), ("CURRENT", repo)):
    print(label, flush=True)
    with mock.patch.object(rollout, "REPO_ROOT", template_root), mock.patch.object(upstream, "REPO_ROOT", template_root), mock.patch.object(tempfile, "tempdir", str(fixtures)):
        results[label] = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(ids))
old, current = results["OLD"], results["CURRENT"]
failures = {case.id(): trace for case, trace in old.failures}
red = old.testsRun == 2 and not old.errors and not old.skipped and set(failures) == set(ids)
red = red and "Related source docs/code drafts" in failures.get(ids[0], "") and "context link Trigger ref" in failures.get(ids[1], "") and "disagrees" in failures.get(ids[1], "")
green = current.testsRun == 2 and current.wasSuccessful() and not current.skipped
raise SystemExit(0 if red and green else 1)
REPLAY
```

Runner rc0 — contrast proved. Если loader/harness errors, только один FAIL, другой failure reason или CURRENT red/skip, recipe rc1 и acceptance не закрывается.

## Proof commands
После test-only расширения guards и затем после narrow repair выполнить один и тот же block из physical checkout. Fixture parent подготовить по plan Commands; каждый раз записать отдельный raw log в объявленном project-local sandbox.

```zsh
(
  export TMPDIR="$PWD/.tmp/f58-packet-template-proof/fixtures"
  "$PYBIN" -B scripts/test_sibling_contract_docs.py \
    SiblingContractDocsTest.test_delivery_guard_keeps_delivered_patterns_optional_canon_and_engine_paths \
    SiblingContractDocsTest.test_delivery_guard_rejects_absent_directory_glob_and_extensionless_paths \
    SiblingContractDocsTest.test_delivered_docs_reference_only_delivered_or_explicit_engine_paths -v
)
```

RED: rc1, testsRun=3, exact-label positive и live corpus реально FAIL по `docs/code`, negative method PASS, errors/skips=0; при subTests записать actual failure count отдельно. GREEN: rc0, testsRun=3, failures/errors/skips=0, отрицательные assertions выполнены. Случайный harness error, expected-failure annotation, skip или просто отсутствие regex match не является acceptance. Это новый Coder-owned proof; Planner его не исполняет.

После scanner GREEN выполнить fresh primary block (2 PASS), replay (OLD 2 semantic FAIL / CURRENT 2 PASS), весь contextual block (14 PASS), composition и source/helper gates из plan `## Commands`. Contextual body count включает повтор трёх scanner selectors, не означает full modules/suite или hosted CI. Эти команды и portable `"$PYBIN"` не заменяются прежними logs; private absolute interpreter/path в public artifacts не записывать.

## Review route
- `Primary artifact`: `docs/code_reviews/261113_2345_packet_template_drift.md`
- `Lane type`: `code review` — non-doc Python/Copier targets; второго live host нет.

## Critical invariants / traps / bypass paths
- Совпадающие ошибочные Copier-пары дают parity GREEN; два semantic positive methods нужны отдельно.
- Upstream synthetic `_request_text` или полная замена Trigger ref скрывают дефект; разрешена только finite token map.
- Rollout dry-run rc0 сам по себе не доказывает filled row; exact line assertion и отсутствие точного old hint обязательны.
- Discovery/composition fast/full не исполняет новые methods, full/s03 inheritance не является hosted-run result.
- Notice schema proof проверяет форму, review — смысл обеих corrections/checks; source notice/commit не доказывают sibling adoption.
- Live scanner RED не перекрывается packet primary GREEN. Exact-prefix span exception не скрывает RHS/links/следующие строки; отсутствующий path отвергается, объявленный delivered extensionless path остаётся допустимым. Fixtures не вводят global whitelist/blacklist.

## Notes for Coder
Plan — task truth, draft — executable contract. Новый helper/schema/target или изменение strict guards требует Architect reroute до widening. Исходная F58 row и F29 остаются unchanged/open/null; source plan не создаёт promotion/backlink. Фактическая доставка в sibling и публикация не выполняются этим slice.

## Review stamps (append-only)
- Planner финализировал contract по current source и helper-derived ref/provenance; actual implementation, semantic RED/GREEN, notice validity и independent review ещё не выполнены.
- [2026-11-14 01:56 MSK] (Planner) In-place rewrite после A-Q1: восемь exact targets/deleted_paths=[], oracle-derived docs_or_tests_only ref, top-level scanner matrix/test-only RED/negative-preserving GREEN, сохранённые packet map/replay и полный fresh contextual route. Предыдущий stamp — исторический checkpoint семифайлового contract. Семифайловый WIP и historical outputs сохранены; scanner correction, новое whole acceptance и independent review принадлежат Coder/Reviewer.
