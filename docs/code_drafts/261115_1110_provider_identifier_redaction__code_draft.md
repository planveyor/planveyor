# Code draft: приватность provider identity в публикуемом дереве

**Date:** 2026-11-15 14:25 MSK
**Cluster:** workflow
**Related plan:** `docs/plans/261115_1110_provider_identifier_redaction.md`
**Author role:** Planner
**Status:** draft

## Meta (machine-readable JSON)
```json
{
  "code_draft_meta": {
    "plan": "docs/plans/261115_1110_provider_identifier_redaction.md",
    "cluster": "workflow",
    "targets": [
      {"path": "scripts/codex_session_context.py", "kind": "py"},
      {"path": "scripts/review_range_scaffold_engine.py", "kind": "py"},
      {"path": "bin/planveyor", "kind": "sh"},
      {"path": "scripts/oss_release_scan.py", "kind": "py"},
      {"path": "scripts/test_codex_session_context.py", "kind": "py"},
      {"path": "scripts/test_contract_authority_provenance.py", "kind": "py"},
      {"path": "scripts/test_planveyor_review_range_init.py", "kind": "py"},
      {"path": "scripts/test_oss_release_scan.py", "kind": "py"},
      {"path": "scripts/test_doc_lint.py", "kind": "py"},
      {"path": "scripts/test_codex_session_stats.py", "kind": "py"},
      {"path": "scripts/test_contract_authority_sessions.py", "kind": "py"},
      {"path": "scripts/test_planveyor_bare_entrypoints.py", "kind": "py"},
      {"path": "scripts/test_planveyor_init_capture.py", "kind": "py"},
      {"path": "scripts/test_review_artifact_lint.py", "kind": "py"},
      {"path": "scripts/test_sibling_runbook.py", "kind": "py"},
      {"path": "SECURITY.md", "kind": "doc"},
      {"path": "SECURITY.ru.md", "kind": "doc"},
      {"path": "docs/plans/README.md", "kind": "doc"},
      {"path": "docs/plans/_template.md", "kind": "doc"},
      {"path": "docs/code_drafts/_template.md", "kind": "doc"},
      {"path": "docs/rollout_packets/_template.md", "kind": "doc"},
      {"path": "copier_template/docs/plans/README.md", "kind": "doc"},
      {"path": "copier_template/docs/plans/_template.md", "kind": "doc"},
      {"path": "copier_template/docs/code_drafts/_template.md", "kind": "doc"},
      {"path": "copier_template/docs/rollout_packets/_template.md", "kind": "doc"},
      {"path": "docs/plans/261101_0052_ci_test_expectations_rebuild.md", "kind": "doc"},
      {"path": "docs/code_drafts/261101_0052_ci_test_expectations_rebuild__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261101_0052_ci_test_expectations_rebuild.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261101_0052_ci_test_expectations_rebuild/reviewer_code_risk_20261101011051Z.json", "kind": "json"},
      {"path": "docs/plans/261101_1252_ci_runtime_timing_diagnostics.md", "kind": "doc"},
      {"path": "docs/code_drafts/261101_1252_ci_runtime_timing_diagnostics__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261101_1252_ci_runtime_timing_diagnostics.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261101_1252_ci_runtime_timing_diagnostics/reviewer_code_risk_20261101T160418Z.json", "kind": "json"},
      {"path": "docs/plans/261104_0314_ci_python_compat_subset.md", "kind": "doc"},
      {"path": "docs/code_drafts/261104_0314_ci_python_compat_subset__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261104_0314_ci_python_compat_subset.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261104_0314_ci_python_compat_subset/reviewer_code_risk_20261104T031325Z.json", "kind": "json"},
      {"path": "docs/plans/261105_0005_ci_reduce_duplicate_close_checks.md", "kind": "doc"},
      {"path": "docs/code_drafts/261105_0005_ci_reduce_duplicate_close_checks__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261105_0005_ci_reduce_duplicate_close_checks.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261105_0005_ci_reduce_duplicate_close_checks/reviewer_code_risk_20261105T011052Z.json", "kind": "json"},
      {"path": "docs/plans/261106_1456_ci_native_policy_witness_inventory.md", "kind": "doc"},
      {"path": "docs/code_drafts/261106_1456_ci_native_policy_witness_inventory__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261106_1456_ci_native_policy_witness_inventory.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261106_1456_ci_native_policy_witness_inventory/reviewer_code_risk_20261106T142507Z.json", "kind": "json"},
      {"path": "docs/plans/261106_2051_ci_s11_functional_witness.md", "kind": "doc"},
      {"path": "docs/code_drafts/261106_2051_ci_s11_functional_witness__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261106_2051_ci_s11_functional_witness.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261106_2051_ci_s11_functional_witness/reviewer_code_risk_20261106T212532Z.json", "kind": "json"},
      {"path": "docs/plans/261108_1651_ci_fast_full_result_aggregation.md", "kind": "doc"},
      {"path": "docs/code_drafts/261108_1651_ci_fast_full_result_aggregation__code_draft.md", "kind": "doc"},
      {"path": "docs/code_reviews/261108_1651_ci_fast_full_result_aggregation.md", "kind": "doc"},
      {"path": "docs/code_reviews/assets/261108_1651_ci_fast_full_result_aggregation/reviewer_code_risk_20261108T171437Z.json", "kind": "json"},
      {"path": "docs/code_drafts/261112_2300_manager_init_bootstrap_pointers__code_draft.md", "kind": "doc"},
      {"path": "docs/code_drafts/261113_2345_packet_template_drift__code_draft.md", "kind": "doc"},
      {"path": "docs/contract_notices/261115_1110_provider_identifier_redaction.json", "kind": "json"}
    ],
    "deleted_paths": [],
    "machine_authority_decision_ref": {
      "applicability": "not_applicable",
      "reason_code": "no_machine_authority_change",
      "carrier_sha256": "d435d5a496b546069ce71672025c9ead04a3366aa611afb39abdfe8e3480e204"
    }
  }
}
```

## Provenance / session context
- Source plan provenance: `reuse PLAN_PATH carrier unless this draft is created/imported/backfilled separately`
- Relation: `continued-here`
- Thread ID: `<REDACTED>`
- Parent thread ID: `N/A (why=not exposed by env, wrapper receipts, or session stats)`
- Session SID: `N/A (why=.planveyor.session.planner is missing or empty)`
- Launch surface: `unknown (why=no env, wrapper receipt, or session stats origin identified the launch surface)`
- Captured from: `env`
- Captured at: `2026-11-15T11:11:01Z`
Источник — external `planveyor_plan_provenance_context --section code-draft --session-key planner --format markdown` с current project. Вывод захвачен в memory; present identity маскируется до записи этого файла и его hashes. Это audit context, не route authority. Derived ref заморожен только по validated current oracle; semantic core не копируется/не меняется.

## Purpose
Исполнимый Owner B2 contract после решения16.11.2026 и Architect A-OWNER-B2: прежние56 literal targets (15 code/test,41 docs/registry), deleted_paths=[], original cleanup30 и immutable review lineage сохраняются. Единственная новая Coder delta — дополнительные assertions/subcase внутри existing `scripts/test_codex_session_context.py::CodexSessionContextTests.test_markdown_preserves_na_metadata_and_redacted_idempotence`. Оба working helpers второго review и остальные55 target bytes frozen. Нестандартный непустой key без pointer даёт прежнюю точную private reason в context/JSON/KV и публичный Session SID REDACTED; empty/five-role reasons сохраняются точно. Текущее поведение ожидается GREEN, source correction/новый RED не требуются.
A-RQ2 отменён Owner: его sidecar, transport/parser switch, новый no-value marker, отдельная normalization и execution phases не являются permission. Датированные review stamps ниже — append-only history прежних contracts. Это единственный executable draft текущего plan после нового literal handoff; historical cleanup drafts остаются targets. Original cleanup/historical harness pin — `3f5b2c1a903e92eea9551919a18e923eb4045a2e`; working-source preservation witness — immutable second-Reviewer run183216Z, не moving HEAD и не новая route authority. B1 historical-fixed/R-Q1 closed; B2 остаётся Reviewer-owned/open до current test pinning/full proof и same-file closure.

## Reviewability preflight receipt
- `proof-path class`: `checked-in repo-local helper` — existing renderers/scanner, unittest, read-only Git blobs и standard Python capture; нового checked-in helper/launcher/config нет.
- `mandatory primary lane`: test-only pinning existing missing-value method на unchanged working helpers → writer-green13. Empty/five-role точные причины и custom-key private reason/public SID REDACTED проверяются отдельно; expected GREEN current behavior, без artificial RED/source correction. Source/private JSON/KV/root/caller/authority controls сохраняются. Initial privacy/B1/A-Q1 RED→GREEN — historical witnesses без destructive replay; свежие focused/full/scanner/readback lanes обязательны.
- `mandatory non-primary carrier / contextual lane`: independent fallback, existing-plan preserve, existing-draft preserve, plan→draft copy, safe rerun; section field cardinality 3/3/2; 23 fixture regression tests; byte-exact 30-file cleanup/direct hashes; seven terminal consumers/not_current; four source/Copier pairs, bilingual SECURITY/stamp, final notice semantic checks и all-tree publication scan.
- A-Q1 contextual closure сохранён в WIP/Evidence: historical pinned harness baseline дал три negative assertion failures без loader errors, corrected focused9/contextual124 прошли. Пять direct-call contexts, реальные root/semantic/related-bundle positive assertions и distinct default/environment/CLI/main controls не меняются A-RQ2. Исходный contextual124 failures3/errors6 не waived; свежие9/124 обязательны после новой correction, прежний GREEN не новая acceptance.
- `exact helper path + support files`: текущий mutable chunk только один existing method `scripts/test_codex_session_context.py`. Original helpers `scripts/codex_session_context.py` / `scripts/review_range_scaffold_engine.py`, scanner, остальные tests, `bin/planveyor` и все docs/registry targets — preserved WIP/read-only в этом slice. `scripts/doc_lint.py`, `scripts/test_sibling_contract_docs.py`, `scripts/plan_lint.py`, `scripts/review_artifact_lint.py`, `scripts/i18n_pairs.py`, `scripts/run_test_shard.py`, `scripts/consumer_contract.py`, `scripts/test_shards.json` — read-only consumers/harness, не escape hatch.
- `dependent tests / dependent docs / known consumer paths`: все mutable пути только в metadata; source emitters → tracked Markdown; collect_context/render_kv/main JSON и facade caller env → private machine consumers; source/Copier templates → future sibling upgrade; existing scanner Finding/API/text/JSON → публикационный blocker, не новая authority/route. SECURITY pair — policy; historical compact/support hash readers — compatibility, не fresh historical re-review.
- `preconditions / seed-discovery`: physical current checkout с commit HEAD; prepared macOS/Python 3.12 + requirements-dev.lock, Git/zsh/rg; trusted PYBIN/PATH. Tests создают свои явно synthetic fixtures только под project-local TMPDIR/TMPPREFIX. Source subprocess удаляет inherited PYTHONPATH, ставит scripts перед physical root только в своём sys.path и сохраняет cwd=root; facade/consumer environment не получает source PYTHONPATH. Не нужны provider login, реальные IDs или изменение local session pointers. Baseline blobs читаются через captured Git stdout только в memory.
- `reroute rule`: дополнительный publisher, cleanup artifact/hash dependency, несовместимый historical consumer, новый helper/ABI/schema/target — Architect до widening. RED mandatory lane запрещает Ready for Review; partial GREEN/old scanner 0 blockers не закрывают outcome.
- `perceptual truth-source split`: `structural/repo-backed carrier preferred; screenshot OCR/template matching/pixel search = debug-only; built-in LLM image reading over captured canonical artifact = bounded fallback; repeated image-based fallback => helper gap/follow-up`.
- Retention: `.tmp/provider_identifier_redaction/sandbox/` — transient local sanity fixtures only. Raw provider-bearing stdout/stderr, baseline bytes и private-value mapping не сериализуются даже туда. Durable path/count/rc/field summary — current plan Evidence; independent proof — current single review. Новые own carriers очищаются до hashes.
- Runtime/stateful/UI/API-schema emitter/one-shot dispatch lanes: `N/A (why=no live runtime/UI/new dispatch or schema; existing machine JSON/KV and command arguments unchanged)`.
- Truth-host fixture matrix: `N/A (why=not a fan-in/readback helper with authoritative truth hosts)`.
- Golden Path execution: `N/A (why=source publication fix; no live sibling upgrade/adoption lifecycle executes here)`.

## Modification chunks / consumer contract
Числовые anchors исходных privacy chunks относятся к fixed baseline либо указанному working source; function/section names определяют materialized WIP. Это сохранённый результат и proof inventory, не повторное поручение реализации. Current Owner B2 разрешает только additional subcase/assertions одного existing test method; все остальные55 targets frozen. Точные current assertions и byte-preservation proof — в Owner B2 contract ниже.
| Target family | Exact chunk / preserved boundary |
| --- | --- |
| `scripts/codex_session_context.py` | Frozen whole file SHA `d79f44c379e7b696d2ce6511b0a2ac2d580924e577be402b99ac9fe6e834e9a0`. Existing `collect_context:272–361`, finite `_markdown_identity/render_markdown:364–415`, `render_kv:418–434`, `parse_args:437–460`, `main:463–483` сохраняются побайтно; no refactor/sidecar/flags/new marker. Field-specific empty/five-role reasons и custom SID overscrub — current representation rule, не authenticated raw-presence signal. |
| `scripts/review_range_scaffold_engine.py` | Frozen whole file SHA `752f45b247d21f0a7e43318bf543cd80109d18b2d8fddbdfe35af9cf48a1c863`. Embedded private JSON helper transport/collector:1134–1214, finite renderer:1217–1249/callsite:1573, existing fallback и DRAFT copy сохраняются. Final identity scrub:544–573 после ОБОИХ preserve:899–912 и до publish:944–952 не меняется; no Markdown transport/parser или новая legacy normalization. |
| `bin/planveyor` | Только комментарий `:224–225`. Caller CODEX_THREAD_ID passthrough `:247`, clean-child env и public syntax неизменны. |
| `scripts/oss_release_scan.py` | Existing GENERIC_RULES `:97–111` / `_line_findings:904–922` получают finite provider_identifier, blocker во всех scopes. Existing `_finding`, masked token, text/JSON schema/exit/input guards сохраняются. `safe_path:855–866` скрывает UUID только в output path; bare UUID не создаёт finding. Нет test/path/word/version allowlist или перезаписи input. |
| `scripts/test_codex_session_context.py` | Existing `CodexSessionContextTests.test_markdown_preserves_na_metadata_and_redacted_idempotence:218–242`: сохранить три original top-level statements/loops и assertions, добавить exact empty controls и synthetic noncanonical missing-key context/actual CLI JSON/KV/Markdown subcase. Другие methods/imports/bytes этого module и весь `scripts/test_planveyor_review_range_init.py` frozen; no new IDs/modules. |
| Шесть fixture-only test modules | Только десять construction contexts из матрицы ниже. Собранные runtime strings, assertions, test/class definitions и prefix semantics не меняются; остальные UUID literals не становятся edit targets. |
| `scripts/test_doc_lint.py` | Materialized A-Q1 five-context isolation/real positive traversal, три unchanged negative checks и четыре distinct default/environment/CLI/main controls — read-only WIP. Fresh focused9/contextual124 mandatory; новые harness/source/import edits не поручаются. |
| Четыре source/Copier pairs | Сохранённые policy/identity строки README и трёх templates уже допускают REDACTED/N/A со ссылкой SECURITY. Это часть frozen55 WIP; проверить прежние3/3/2, engine policy pointer и четыре byte-equal пары, не переписывать. |
| `SECURITY.md:23` / `SECURITY.ru.md:24` | Materialized узкое publication exception/current i18n stamp сохраняются. Только strict check/readback; никакой новой stamp/page mutation в Owner B2 slice. |
| Literal 30 historical targets | Только provider values на pinned locations и перечисленные direct hashes. Запрещены JSON parse/reserialize, массовый whitespace/reformat и snapshot/bundle_sha256/hash_basis_payload updates. |
| Извещение | Coder уже заменил inventory stub final object; сохранить его WIP и повторить existing shape/semantic checks. Любой stub/неполный notice блокирует Ready for Review/stage/commit. Только пять existing fields; engine_changes непустой по смыслу. Sibling checks используют существующие безопасные public команды, а не engine unittest. |

### Four exact source/Copier pairs
В обеих копиях policy pointer — literal engine reference `"$PLANVEYOR_RUNTIME_ROOT/SECURITY.md"`. Не создавать target-local SECURITY copy и не добавлять Markdown link, который требует недоставленный sibling-root файл. Existing delivered reference/facade scanners входят в contextual proof.
- `docs/plans/README.md` ↔ `copier_template/docs/plans/README.md`.
- `docs/plans/_template.md` ↔ `copier_template/docs/plans/_template.md`.
- `docs/code_drafts/_template.md` ↔ `copier_template/docs/code_drafts/_template.md`.
- `docs/rollout_packets/_template.md` ↔ `copier_template/docs/rollout_packets/_template.md`.

## Writer test contract
### Field-level producer/consumer inventory
- Working emitters `render_markdown`, embedded `_render_plan_provenance` и final publisher сохраняют finite per-field safe-marker implementation. Ordinary UUID/opaque и arbitrary/suffixed marker payload вне catalogs маскируются; одинаковый safe marker не объявляется proof исходной presence.
- Private `collect_context` / JSON / KV, target-root/caller passthrough и authority observation не меняются. Existing public facade target/runtime decoy и caller set/unset/empty methods сохраняют positive machine identity/source assertions; одинакового Markdown placeholder недостаточно.
- Scanner producer/emitters `_line_findings/_finding/print_text/print_json/exit_code` уже materialized: `provider_identifier/blocker`, masked token/path, прежний schema/CLI. Makefile direct threshold и `scripts/verify_suite.py` — read-only consumers; пять verify-suite classes остаются contextual group. `scripts/test_runtime_portability.py` — `N/A (why=PERSONAL_PATH_RE/import contract unchanged)`.
- Existing stats-parent и authority methods сохраняют raw context/KV/JSON/envelope/generation assertions. Independent fresh helper, действительно unavailable-helper fallback, existing plan, existing draft и raw-stage copy regressions остаются прежними с metadata/idempotence и field sets3/3/2.
- Fallback fixture helper отсутствует, выбран fixture runtime; прежняя receipt-derived thread classification `captured_from=env` сохраняется. Copy seam `_run_renderer` / `DRAFT_RENDERER_SOURCE` / `args[-3]` и original renderer calls не меняются. Ни один из этих методов не расширяется в текущем Coder slice.
- Все existing B1 privacy assertions/inputs, lineage/reuse/log/source и scanner controls сохраняются. Новые synthetic UUID, если когда-либо нужны в source fixtures, собираются из частей; в Owner B2 subcase достаточно безопасного synthetic session key без identity/pointer.


## Owner B2 no-value contract

Authority — PLAN_PATH::Solution Owner B2, единственный verbatim Owner block16.11.2026 и Architect A-OWNER-B2/closed P-Q2/R-Q2. A-RQ2 отменён; его dated stamps/receipts — история. Public no-value boundary остаётся как во втором dual review: empty key и пять normalized roles сохраняют exact existing reasons, nonempty noncanonical missing SID выводится REDACTED. Новых absence claims, signals, serializers, helper formats, parsers или restored normalization нет.

### Единственный mutable method
`scripts/test_codex_session_context.py::CodexSessionContextTests.test_markdown_preserves_na_metadata_and_redacted_idempotence` (current lines218–242). Coder добавляет assertions/subcase внутри этого existing method, сохраняет все original checks. Существующие три top-level statements — initial empty fixture, section/metadata/idempotence loop и five-role loop — остаются AST-identical ordered subsequence; дополнительные exact-empty controls и custom subcase добавить рядом, без переписывания старых loops. Никаких import changes/new method/module/target.

| Control | Private/machine assertion | Public assertion |
| --- | --- | --- |
| Empty key, no identity/pointer | Exact thread reason `N/A (why=CODEX_THREAD_ID and wrapper receipts did not expose a live thread id)`; parent `N/A (why=not exposed by env, wrapper receipts, or session stats)`; SID `N/A (why=session key was not provided and ROLE env is empty)`. Existing context assertions сохраняются, exact checks добавляются. | Direct render/actual CLI всех sections сохраняют допустимые exact reasons; fields/order3/3/2 и metadata сохранены. Parent отсутствует в packet. |
| Five roles `architect/planner/coder/reviewer/manager` | Existing loop сохраняет exact `N/A (why=.planveyor.session.<role> is missing or empty)`; никаких identity/pointers/env/receipt. | Каждый role во всех3 sections сохраняет exact SID reason и остальные current fields. |
| Nonempty non-five-role custom key | Ключ собрать как `"_".join(("synthetic","custom","missing"))`; убедиться, что он не role и fixture pointer отсутствует. Exact source-generated private SID reason `"N/A (why=.planveyor.session." + key + " is missing or empty)"` остаётся в context, asdict/JSON и KV. | Session SID точно `<REDACTED>` в plan/code-draft/packet; весь custom reason отсутствует в public output. Thread/parent сохраняют current exact missing reasons, metadata/order/cardinality3/3/2 unchanged. |

### Fixture и actual readback
- Всё выполняется внутри existing method с собственным project-local TemporaryDirectory и `mock.patch.dict(os.environ, {}, clear=True)`: no supplied thread/parent/SID, ROLE, receipt или session pointer. Existing `--root` выбирает fixture; явный absent `--stats-script` исключает случайный внешний stats source. Source environment/consumer не изменяются.
- Использовать существующие `MODULE.parse_args/collect_context/render_markdown/render_kv/asdict`. Сохранить old empty/five-role controls; добавить same-fixture CLI через `sys.executable` и physical `MODULE_PATH` с теми же `--root/--session-key/--stats-script/--captured-at`. CLI cwd — physical `REPO_ROOT`, все stdout/stderr captured only in memory. Public CLI выполняется для всех трёх `--section`, machine CLI отдельно для `--format json` и `--format kv`.
- Для custom key проверить actual machine rc0 и exact reason, CLI JSON seven legacy fields/omission absent authority_context и KV key/value equality; context asdict сохраняет свой existing optional authority_context. Не подменять private equality одинаковым REDACTED. Public direct render и CLI: rc0, exact SID REDACTED, private reason не попал в output, labels/order3/3/2, metadata совпали с controlled context; fixed captured-at исключает clock noise.
- Новые assertions — boolean/field/count с fixed safe messages. Нельзя печатать captured output, raw assertion traces или values даже при отказе; secret/provider-bearing diagnostics остаются in-memory. Ни mock return context/findings, ни новый API seam не нужны.
- Actual additional case должен быть выполнен в existing method, а не добавлен как skipped/unreachable fixture. Сначала добавить test pinning, затем writer-green13; current implementation уже соответствует Owner и ожидается GREEN. Полный suite на прежнем untouched test файле не доказывает новое pinning.

### Preservation и критерии handoff
- Working helper SHA: `scripts/codex_session_context.py=d79f44c379e7b696d2ce6511b0a2ac2d580924e577be402b99ac9fe6e834e9a0`; `scripts/review_range_scaffold_engine.py=752f45b247d21f0a7e43318bf543cd80109d18b2d8fddbdfe35af9cf48a1c863`. Они и остальные55 target bytes frozen по immutable second-review snapshot; `PRIVATE_ABI` ниже проверяет это вместе с method boundary.
- Original test file SHA `a8dc30b00aff5fb32816be3ca846681646a27d03aa5289dbaa66ff96bd952307` и outside-method SHA `d94d583fd5e51f80d57e68fb8ae5b7316014292aaa150dbc94b23d25006ecd52` — direct source-file/statement witnesses, не hashes provider values или новая authority. После Coder file обязан измениться только внутри указанного method, прежние statements сохранены. Простое изменение hash не доказывает смысл assertions: Reviewer читает diff и actual new CLI/private/public case.
- Current phase-start — writer-green13 после test-only addition, затем fresh harness-green9/scanner-green6/writer-green13, post-cleanup и all-green108/23/124/1. Failures/errors/skips0, no selector reduction. Исторические privacy/B1 RED и A-Q1 baseline — bounded witnesses без reset/stash/clean/replay source.
- Все existing cleanup30/provider65/keep62/direct9/29/14/order, fixtures6/10, A-Q1 root/default/negative/traversal, notice/i18n/four pairs/composition/scans/historical consumers/source authority сохраняются. B2 закрывает только independent Reviewer в том же live review по Owner/new proof; ни этот draft, ни old GREEN/receipt не закрывают current red.


## Scanner test contract
Материализованный scanner contract ниже сохраняется read-only в Owner B2; это inventory/proof уже реализованного initial outcome, не поручение добавлять новые cases/менять scanner сейчас. Current Coder delta ограничена одним missing-value method, existing scanner IDs/assertions/grammar остаются прежними.
Новые scanner cases добавляются в existing methods из `Source proof selector groups.scanner_positive`; negative/source-self-clean — existing selectors. `test_s0_generic_gap_detection_and_masking` сохраняет прежние generic assertions и добавляет structured/prose/mixed/test-path matrix; `test_renderers_and_api_mask_tokens` — provider API/text/JSON/path; `test_archive_manifest_metadata_is_scanned_and_masked` — scopes/archive. Negative cases расширяют `test_generic_negative_controls_do_not_trigger_blockers`. Все прежние assertions сохраняются. Новых scanner method IDs нет: fixed contracts-b module policy требует exact manifest membership; manifest/runner остаются read-only. Existing make_repo/write/track/run_scan/json_scan используются без нового helper.
- Structured matrix: все девять принятых labels, регистр, оба separators, space/tab без newline; полный canonical hex token 8-4-4-4-12, v4/v7 и отсутствие version restriction; plain, ASCII single/double quotes, backticks, парные *, **, _, __ для key/value. Keys целиком, без произвольных слов между field и value.
- Prose: отдельные SID/session/parent + horizontal whitespace + непосредственно wrapped UUID; без anchor.*UUID и cross-line wildcard.
- Mixed line содержит допустимый operational dispatch/CENSOR/run ID, положительный provider context и слова fake/synthetic/CENSOR; provider finding не подавляется.
- Тот же assembled positive content в tracked scripts/test_*.py блокируется, test/source fixture не получает исключения.
- API/text/JSON/path: сначала assert непустого provider finding, затем severity=blocker, token=<masked>, отсутствие UUID в formatted Finding.path и во всём displayed stdout/stderr/text/JSON. UUID-only diagnostic path с безопасным content не даёт finding.
- Existing scopes/archive metadata сохраняют category/severity/masking, rc1 при --fail-on blocker и rc2 для input errors; --fail-on never не прячет findings.
- Negative controls: REDACTED/N/A/placeholders/описания fields, bare UUID, trace=, unrelated/foo_sid/architect_sid/sid_suffix, dispatch_id/censor_dispatch_id/oracle_run_id/run_id/censor:role:uuid; примыкающие A-Za-z0-9_-; слова между anchor/token и newline. Нет blanket exemption или UUID-only blocker.
- Положительные парные `_`/`__` wrappers распознаются как wrappers до проверки внешних token boundaries. Negative adjacency fixtures добавляют лишний identifier character снаружи допустимой пары либо используют непарный wrapper/более длинный token; валидный emphasis не становится negative case.
- Каждый positive method явно проверяет наличие provider finding до indexing: old rule должен дать semantic FAIL, не IndexError/import error. Negative controls/source-self-clean проходят; собранная runtime positive fixture по-прежнему блокируется.

## Fixture-only modification matrix
| File:baseline line | AST owner / invariant |
| --- | --- |
| `scripts/test_codex_session_stats.py:19` | `CodexSessionStatsTimestampTests.test_local_json_kv_and_table_outputs_keep_utc_instants`, sid construction. Сохранить rollout name, CLI/JSON/KV equality и 2 zones × 2 modes × 2 formats/table. |
| `scripts/test_contract_authority_sessions.py:554` | `ContractAuthoritySessionTests.test_public_resume_wrappers_preserve_child_status_and_cleanup`, sid construction. Семь вручную подготовленных legacy pointers/resume surfaces × child rc 2/0, cleanup/no-provider-log неизменны. |
| `scripts/test_planveyor_bare_entrypoints.py:1398,1418,1440` | Три collab legacy methods из selectors. Полные SID остаются равными; sid_prefix :1417 имеет length8 == full[:8]. Сохранить expansion args/stdout/carrier, missing-rollout rc1/diagnostic и прежний state snapshot. |
| `scripts/test_planveyor_init_capture.py:2269` | `InitCaptureTests.test_role_run_rejects_bad_or_changed_preflight_identity_before_child`, wrong_sid dict value. Сохранить именно mismatched fixture, rc125/precondition_failed/not_started и отсутствие child calls. |
| Тот же файл `:3918,4010` | `test_role_run_control_markers_functional_safety_witness`, две отдельные marker-loop/retry constructions. Оба marker cases, rc126/reasons, failed→successful retry, first receipt/session bytes/lock inode сохраняются. Все три значения отличаются от SUCCESS_SIDS planner, не унифицировать constants. |
| `scripts/test_review_artifact_lint.py:2846` | `ReviewArtifactLintTests.test_final_dual_lane_accepts_plan_resident_runner_session_metadata`, payload sid construction. То же runtime value, findings=[] и metadata assertions. |
| `scripts/test_sibling_runbook.py:287` | `PublicSiblingTests.setUpClass`, embedded fixture_adapter Constant :281–297, inner Python sid assignment line3. Сборка внутри inner code; прежние receipt-path expectation :515, pointer и receipt. Запускается весь shared-fixture PublicSiblingTests class. |

Синтетичность подтверждают собственные temporary homes/rollouts, fake clients, manually written pointers/expansion seams, synthetic payload и provider-free adapter; сравнение с UUID документов этого не доказывает. Сохранить assertions восьми target methods (12/5/3/4/3/19/64/1 call sites), десять construction contexts и 23 selected tests (8 methods + 15 shared-fixture class methods), до subtests. Остальные UUID/operational controls не являются replacement targets.

## A-Q1 fixture-root correction / anti-noop contract

Единственный новый mutable file — `scripts/test_doc_lint.py`. Production `scripts/doc_lint.py`, imports `scripts/test_sibling_contract_docs.py`, manifest/runner и helper policies остаются read-only. Fixed-baseline anchors ниже нужны для поиска existing methods, не для line-number rewriting. Existing `mock` import достаточен; новых fixture helpers/modules/test IDs не добавлять.

| Existing direct-call method | Exact baseline call | Correction и сохраняемый результат |
| --- | --- | --- |
| `test_no_followups_with_memory_dump_only_fails` | `:1116`, `[backlog], root` | Внутри собственного TemporaryDirectory только вызов обрамлён local MODULE.REPO_ROOT и MODULE.PRODUCT_REPO_ROOT = root. Expected findings1 и `NO FOLLOWUPS cannot rely only on memory-dump carriers` assertion :1118–1119 неизменны. |
| `test_handled_state_with_memory_dump_only_fails` | `:1137`, `[report], root` | Тот же bounded local root context. Expected findings1 и `Handled-state cannot rely only on memory-dump carriers` :1139–1140 неизменны. |
| `test_durable_backlog_and_canon_closure_pass` | `:1164`, `[report], root` | Тот же root context охватывает positive anti-noop checks и actual validator. Expected findings[] :1166 неизменен; related bundle обязан включать report и existing durable backlog `docs/followups/260327_1710_followups_range_deadbee_feed123.md`. Canon `docs/roadmap.md` остаётся existing fixture/outcome, semantic-file bundle membership от canon не требуется. |
| `test_descoped_debt_missing_from_harvest_bundle_fails` | `:1287`, `[report], root` | Тот же bounded local root context. Expected findings1, `De-scoped actionable debt is not materialized` и `occupied by slot-XX` assertions :1289–1291 неизменны. |
| `test_descoped_debt_with_promoted_followup_passes` | `:1323`, `[report], root` | Тот же root context охватывает positive anti-noop checks и actual validator. Expected findings[] :1325 неизменен; real related bundle включает report и existing promoted backlog `docs/followups/260327_1038_followups_range_deadbee_feed123.md`. Real source-plan discovery включает `docs/plans/260324_0020_router_slot_lease_controls_and_activity_timestamps.md`; existing promoted target plan/его fixture text сохраняются. |

Выбран один разрешённый A-Q1 вариант: два вложенных/совместных `mock.patch.object(MODULE, "REPO_ROOT", root)` и `mock.patch.object(MODULE, "PRODUCT_REPO_ROOT", root)` внутри каждого из пяти methods вокруг реального вызова. Positional arguments сохраняются. Context не выходит за этот fixture/вызов, автоматически восстанавливает globals, не охватывает class/default/CLI/main-entry methods. Только outer keyword `product_root=root` без nested context не заменяет этот вариант: related traversal заново классифицирует refs без keyword.

В каждом из двух positive contexts ДО/рядом с неизменным actual `lint_harvest_durable_followup_carriers` явно проверяются реальные результаты:

- `MODULE.infer_repo_root_for_path(report, root) == root.resolve()` — выбран именно fixture root.
- `MODULE.is_harvest_followup_semantic_file(report, root)` истинно; аналогично для expected durable/promoted backlog. Это закрывает semantic skip.
- Вызов настоящего `MODULE._collect_related_semantic_files(report, root)` возвращает report и literal expected backlog в resolved paths; нельзя подставить список в mock. В promoted case настоящий `MODULE._collect_source_plan_refs(bundle, root)` содержит literal исходный de-scoped plan. После этого actual validator вызывается в том же root context и existing expected[] сохраняется. Production source :1920–1929 использует те же inference/semantic/traversal functions, а три negative methods не дают заменить guard no-op.

Mock findings/return values, inference, semantic qualification или traversal запрещён; подмена отдельного semantic helper/глобальный class patch не является proof. Fixtures text, negative assertion expressions и все существующие default/environment/CLI/main-entry methods сохраняются. Неприкосновенные методы: `test_guard_uses_product_repo_root_for_sibling_repo_files`, `test_cli_surfaces_sibling_repo_failure_for_explicit_roots`, `test_main_surfaces_harvest_memory_dump_failure`, `test_main_does_not_treat_playbook_as_harvest_receipt`. `harness_focused` ниже содержит все девять existing methods class, без selector suppression.

## Cleanup proof constants
Не-authority proof constants: только SHA-256 исходных ФАЙЛОВ, без provider values или hashes самих IDs. Locations — baseline line → ordinals UUID occurrences, не semantic blacklist. Разрешённый результат сравнивается с pinned original bytes в memory; новый digest вычисляется ПОСЛЕ redaction leaf.
```json
{
  "baseline_commit": "3f5b2c1a903e92eea9551919a18e923eb4045a2e",
  "artifacts": [
    {"path":"docs/plans/261101_0052_ci_test_expectations_rebuild.md","sha256":"a39b2dc3b8c22a761ae1947a8f2718a3c387750b3e94d8f84650905b328bec83","uuid_ordinals":{"69":[1],"523":[1]}},
    {"path":"docs/code_drafts/261101_0052_ci_test_expectations_rebuild__code_draft.md","sha256":"ce3c8f470f167d10786da5512038bc9f1aeffe466d6a22c627b845a84d2da91c","uuid_ordinals":{"38":[1]}},
    {"path":"docs/code_reviews/261101_0052_ci_test_expectations_rebuild.md","sha256":"debdab5072be379cb2b8f153f26e28126fa285998496903a832f85a6ca2ee844","uuid_ordinals":{"33":[1]}},
    {"path":"docs/code_reviews/assets/261101_0052_ci_test_expectations_rebuild/reviewer_code_risk_20261101011051Z.json","sha256":"d186c32f02eb43e31c7ca7e2ad63eda7ff183ccd628cc5f4565abaf49505065c","uuid_ordinals":{"10":[1]}},
    {"path":"docs/plans/261101_1252_ci_runtime_timing_diagnostics.md","sha256":"ae3faf23c4816bdb77c1306f86921b6134c29afe71f92de12e436eec1266ab26","uuid_ordinals":{"65":[1],"66":[1],"421":[1]}},
    {"path":"docs/code_drafts/261101_1252_ci_runtime_timing_diagnostics__code_draft.md","sha256":"14a65f6ae7d116d83d032561a12a73f42b3176562ad7076e27311300d9e58d92","uuid_ordinals":{"38":[1]}},
    {"path":"docs/code_reviews/261101_1252_ci_runtime_timing_diagnostics.md","sha256":"55d1c1358a60d677be43345dc71d8630636f2460c4600144474f36d0ced58cc5","uuid_ordinals":{"16":[1],"36":[1]}},
    {"path":"docs/code_reviews/assets/261101_1252_ci_runtime_timing_diagnostics/reviewer_code_risk_20261101T160418Z.json","sha256":"750124645053d3b889412939658fe6b24d4303bd7c49c9dbc279fa5d53ea0273","uuid_ordinals":{"10":[1]}},
    {"path":"docs/plans/261104_0314_ci_python_compat_subset.md","sha256":"64a5addbb2d32140d7f969d0efef0c66065082912ee1e6c3d8c7ae9f3e72a217","uuid_ordinals":{"67":[1],"68":[1],"69":[1],"179":[1],"180":[1],"181":[1],"182":[1],"183":[1],"571":[1]}},
    {"path":"docs/code_drafts/261104_0314_ci_python_compat_subset__code_draft.md","sha256":"a7e4a5e537bb23d06335e644d57f0ba706c67835be896a0c6e8e0114d098c84e","uuid_ordinals":{"68":[1],"69":[1],"70":[1]}},
    {"path":"docs/code_reviews/261104_0314_ci_python_compat_subset.md","sha256":"413356666bdc44c0e5393093eb562dffff85ba210b2e2b9fdcc76efba0bc636b","uuid_ordinals":{"17":[1],"35":[1],"36":[1]}},
    {"path":"docs/code_reviews/assets/261104_0314_ci_python_compat_subset/reviewer_code_risk_20261104T031325Z.json","sha256":"022e894a368c026da8f4c62f1850d2f3759a75707db4d767b728c9909159996f","uuid_ordinals":{"90":[1]}},
    {"path":"docs/plans/261105_0005_ci_reduce_duplicate_close_checks.md","sha256":"cec14221e7f22b4b7bcb15e9e1003a14b1a6b5d2ee00f90d6ddc76ce06228710","uuid_ordinals":{"63":[1],"64":[1],"65":[1],"265":[1],"283":[2,3,4],"285":[1],"314":[1],"340":[1]}},
    {"path":"docs/code_drafts/261105_0005_ci_reduce_duplicate_close_checks__code_draft.md","sha256":"65c47966c5d2d7c578d76959d52014b34dc0ff4c41b67986271801f955dc75aa","uuid_ordinals":{"31":[1],"32":[1],"33":[1]}},
    {"path":"docs/code_reviews/261105_0005_ci_reduce_duplicate_close_checks.md","sha256":"e6cff666adeac851b2a37049a9e50d21465b22de6b9a3e3911bd9fa0a5882ef2","uuid_ordinals":{"14":[1],"27":[1]}},
    {"path":"docs/code_reviews/assets/261105_0005_ci_reduce_duplicate_close_checks/reviewer_code_risk_20261105T011052Z.json","sha256":"c2b23bbb996b9551c7db3d0b018bf72950b15caf1832cbdddd1b60484be727de","uuid_ordinals":{"6":[1]}},
    {"path":"docs/plans/261106_1456_ci_native_policy_witness_inventory.md","sha256":"9b603cab1ec18ec6cd298122bc997efc5609ae6e011df86ebb0cf127c584e84d","uuid_ordinals":{"68":[1],"416":[1]}},
    {"path":"docs/code_drafts/261106_1456_ci_native_policy_witness_inventory__code_draft.md","sha256":"68f284dfc63000b0a2b6af6082dbfb1138cdb6c9f1f729f4cf81a5bfaa537e61","uuid_ordinals":{"36":[1]}},
    {"path":"docs/code_reviews/261106_1456_ci_native_policy_witness_inventory.md","sha256":"1f161c64546d97d287198ad683b5a2a51c5e1b4ac3b9b212894c72bee278a30f","uuid_ordinals":{"18":[1],"39":[1]}},
    {"path":"docs/code_reviews/assets/261106_1456_ci_native_policy_witness_inventory/reviewer_code_risk_20261106T142507Z.json","sha256":"bc2faed5ba3046aa01a2b8253d6f00643d49a04de195f6dac90e5c677ddac9cf","uuid_ordinals":{"29":[1]}},
    {"path":"docs/plans/261106_2051_ci_s11_functional_witness.md","sha256":"87e555a41ef6bc2586ff5e4db3f17829dd0a2406eecf5afc6632d336dd7ba590","uuid_ordinals":{"67":[1],"479":[1]}},
    {"path":"docs/code_drafts/261106_2051_ci_s11_functional_witness__code_draft.md","sha256":"f91ff276dfa9f49b59dd9989260e9c7fd2e2cc384b6372842fb4398ec7093303","uuid_ordinals":{"40":[1]}},
    {"path":"docs/code_reviews/261106_2051_ci_s11_functional_witness.md","sha256":"17e9dc640fab965acc59c56c6b40f5ae8194a406a25296e1f117318dddcdfa68","uuid_ordinals":{"18":[1],"39":[1]}},
    {"path":"docs/code_reviews/assets/261106_2051_ci_s11_functional_witness/reviewer_code_risk_20261106T212532Z.json","sha256":"581cb26d0a8b112ed1c5a9e85e85685bfe76e2d11b92595965976bd96567b201","uuid_ordinals":{"31":[1]}},
    {"path":"docs/plans/261108_1651_ci_fast_full_result_aggregation.md","sha256":"eb300a0d399610fe3ab023302a6a9a5340638500a7f8f6937c04f187206e39fa","uuid_ordinals":{"69":[1],"621":[1]}},
    {"path":"docs/code_drafts/261108_1651_ci_fast_full_result_aggregation__code_draft.md","sha256":"e72f11466e8c64eb8c068ca786de8303df41d977149b13203361e9e187a67184","uuid_ordinals":{"38":[1]}},
    {"path":"docs/code_reviews/261108_1651_ci_fast_full_result_aggregation.md","sha256":"f8f4954c32483e33af7f5f3e83e82e27c124818b25bae22e83a91d70ea0e7a88","uuid_ordinals":{"16":[1],"34":[1]}},
    {"path":"docs/code_reviews/assets/261108_1651_ci_fast_full_result_aggregation/reviewer_code_risk_20261108T171437Z.json","sha256":"5f314c4ece23b211900300fb5670bd018d24e5c443cae2d8063bf96e64720370","uuid_ordinals":{"59":[1]}},
    {"path":"docs/code_drafts/261112_2300_manager_init_bootstrap_pointers__code_draft.md","sha256":"d2717bbad8ddac1e33a8a2d4eebc0a2fc7cd322020fe7e913c7697d5956bcaf7","uuid_ordinals":{"50":[1]}},
    {"path":"docs/code_drafts/261113_2345_packet_template_drift__code_draft.md","sha256":"245759282f7f70ef725d0c239f1c8287fa467ae2204513d110d057a16db77f89","uuid_ordinals":{"62":[1],"69":[1]}}
  ]
}
```

Provider replacements — 65, ещё 62 UUID occurrences сохраняются. В plan261104_0314 строки179–183 меняют только колонку Actual provider SID. В plan261105_0005 строка283 меняет occurrences2/3/4, operational CENSOR occurrence1 сохраняется. В draft261113_2345 строка69 меняет только thread occurrence1, oracle occurrence2 сохраняется.
Первые два JSON меняют ТОЛЬКО верхний thread_id, их sid — logical profile marker — сохраняется. Остальные пять JSON меняют ТОЛЬКО верхний sid. Вложенные target_snapshot/hash_basis/hash_basis_payload/bundle_sha256/files/proof_binding/qualification byte-identical.

## Direct-hash mapping
Fresh fixed-string graph pinned baseline: 9 referenced artifacts, 29 occurrences, 14 inbound files, каждое вхождение посчитано один раз. Whole tracked-tree discovery не нашёл входящих ссылок вне literal30. Сама baseline map сохраняет OLD file hashes как witnesses, а не как support claims для перезаписи.
| Artifact | Old file SHA-256 | Expected after redaction/hash repair | Incoming scoped locations |
| --- | --- | --- | --- |
| `docs/code_reviews/assets/261101_0052_ci_test_expectations_rebuild/reviewer_code_risk_20261101011051Z.json` | `d186c32f02eb43e31c7ca7e2ad63eda7ff183ccd628cc5f4565abaf49505065c` | `29d047a60d7fc6c81834d5bc1cde84fb9880ac714fad95080288bf20cb042636` | `docs/plans/261101_0052_ci_test_expectations_rebuild.md:520` ×1; `docs/plans/261101_0052_ci_test_expectations_rebuild.md:523` ×1; `docs/code_reviews/261101_0052_ci_test_expectations_rebuild.md:25` ×1 |
| `docs/code_reviews/assets/261101_1252_ci_runtime_timing_diagnostics/reviewer_code_risk_20261101T160418Z.json` | `750124645053d3b889412939658fe6b24d4303bd7c49c9dbc279fa5d53ea0273` | `a20e0573ecbc39b8bc4bfbee7fc88a7df9cfd94ba33c387cf03326221dd5dffc` | `docs/plans/261101_1252_ci_runtime_timing_diagnostics.md:418` ×1; `docs/plans/261101_1252_ci_runtime_timing_diagnostics.md:421` ×1; `docs/code_reviews/261101_1252_ci_runtime_timing_diagnostics.md:26` ×1 |
| `docs/code_reviews/assets/261104_0314_ci_python_compat_subset/reviewer_code_risk_20261104T031325Z.json` | `022e894a368c026da8f4c62f1850d2f3759a75707db4d767b728c9909159996f` | `477b0fe5d71bac8d9bf839e6e273f6de2e582358325ef2149a1391894ac63686` | `docs/plans/261104_0314_ci_python_compat_subset.md:594` ×1; `docs/code_reviews/261104_0314_ci_python_compat_subset.md:122` ×1 |
| `docs/code_reviews/assets/261105_0005_ci_reduce_duplicate_close_checks/reviewer_code_risk_20261105T011052Z.json` | `c2b23bbb996b9551c7db3d0b018bf72950b15caf1832cbdddd1b60484be727de` | `b9f21bea8db67bc5d3baca23627272839a0c7b68102fd4b2191d3ca3aaeb7887` | `docs/plans/261105_0005_ci_reduce_duplicate_close_checks.md:332` ×1; `docs/code_reviews/261105_0005_ci_reduce_duplicate_close_checks.md:21` ×1 |
| `docs/code_reviews/assets/261106_1456_ci_native_policy_witness_inventory/reviewer_code_risk_20261106T142507Z.json` | `bc2faed5ba3046aa01a2b8253d6f00643d49a04de195f6dac90e5c677ddac9cf` | `047193f0faf1ba64de26569b9624381ce0825eb02a21e18518426fed0f8db0e4` | `docs/plans/261106_1456_ci_native_policy_witness_inventory.md:434` ×1; `docs/plans/261106_1456_ci_native_policy_witness_inventory.md:446` ×1; `docs/code_reviews/261106_1456_ci_native_policy_witness_inventory.md:24` ×1; `docs/code_reviews/261106_1456_ci_native_policy_witness_inventory.md:126` ×1 |
| `docs/code_drafts/261106_2051_ci_s11_functional_witness__code_draft.md` | `f91ff276dfa9f49b59dd9989260e9c7fd2e2cc384b6372842fb4398ec7093303` | `507101e4831b3fd5a708b0f638ad481721b25c17ea5e68c90dd49386dbd1e290` | `docs/plans/261106_2051_ci_s11_functional_witness.md:459` ×1; `docs/plans/261106_2051_ci_s11_functional_witness.md:464` ×1; `docs/plans/261106_2051_ci_s11_functional_witness.md:468` ×1 |
| `docs/code_reviews/assets/261106_2051_ci_s11_functional_witness/reviewer_code_risk_20261106T212532Z.json` | `581cb26d0a8b112ed1c5a9e85e85685bfe76e2d11b92595965976bd96567b201` | `15220e7366b36a37066820bab02637a87fc7e7a42704eb8a46645eff043406ce` | `docs/plans/261106_2051_ci_s11_functional_witness.md:497` ×1; `docs/code_reviews/261106_2051_ci_s11_functional_witness.md:24` ×1; `docs/code_reviews/261106_2051_ci_s11_functional_witness.md:138` ×1 |
| `docs/code_drafts/261108_1651_ci_fast_full_result_aggregation__code_draft.md` | `e72f11466e8c64eb8c068ca786de8303df41d977149b13203361e9e187a67184` | `27b9006bc59a733823c6b5857925939ced02980de971a49b7ee89592da975be5` | `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:600` ×1; `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:608` ×1; `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:610` ×1 |
| `docs/code_reviews/assets/261108_1651_ci_fast_full_result_aggregation/reviewer_code_risk_20261108T171437Z.json` | `5f314c4ece23b211900300fb5670bd018d24e5c443cae2d8063bf96e64720370` | `ba4914bc343483a0dad28664ad4a400fabbba544d8ca16fd37ddd28e709022ab` | `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:674` ×1; `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:679` ×1; `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:681` ×1; `docs/plans/261108_1651_ci_fast_full_result_aggregation.md:685` ×1; `docs/code_reviews/261108_1651_ci_fast_full_result_aggregation.md:24` ×1; `docs/code_reviews/261108_1651_ci_fast_full_result_aggregation.md:114` ×1 |

Порядок: 16 leaves (9 drafts + 7 JSON) → новые hashes семи JSON и двух referenced drafts → 14 parents (7 plans + 7 reviews). Меняются только 29 direct references и provider values. Cycle/новая внешняя dependency — Architect triage до widening.

## Source proof selector groups
Все IDs ниже literal и неизменны Owner B2. Existing missing-value method получает один additional synthetic custom-key subcase и exact controls без нового test ID. Остальные methods/contexts/scanner matrix materialized и сохраняются; original privacy/B1/A-Q1 RED→GREEN — historical witnesses без source replay. Writer full partition/scanner contracts-b membership, manifest/runner и все группы/порядок неизменны; composition не доказывает test bodies.
```json
{
  "writer_new": [
    "scripts.test_codex_session_context.CodexSessionContextTests.test_markdown_masks_uuid_and_opaque_values_with_section_field_parity",
    "scripts.test_codex_session_context.CodexSessionContextTests.test_markdown_preserves_na_metadata_and_redacted_idempotence",
    "scripts.test_codex_session_context.CodexSessionContextTests.test_markdown_masks_session_stats_parent_without_changing_machine_identity",
    "scripts.test_planveyor_review_range_init.ReviewRangeInitRerunLineageTests.test_fresh_helper_provenance_is_masked_before_plan_to_draft_copy",
    "scripts.test_planveyor_review_range_init.ReviewRangeInitRerunLineageTests.test_fallback_provenance_masks_present_values_and_preserves_metadata",
    "scripts.test_planveyor_review_range_init.ReviewRangeInitRerunLineageTests.test_existing_plan_provenance_is_masked_after_preservation",
    "scripts.test_planveyor_review_range_init.ReviewRangeInitRerunLineageTests.test_existing_draft_provenance_is_masked_after_preservation",
    "scripts.test_planveyor_review_range_init.ReviewRangeInitRerunLineageTests.test_plan_to_draft_copy_masks_raw_stage_provenance",
    "scripts.test_contract_authority_provenance.AuthorityProvenanceTests.test_markdown_redaction_preserves_receipt_authority_observation"
  ],
  "writer_existing": [
    "scripts.test_codex_session_context.ProvenanceFacadeProjectRootTests.test_public_stamp_reads_session_pointer_from_project_root",
    "scripts.test_codex_session_context.ProvenanceFacadeProjectRootTests.test_public_facade_passes_only_a_set_caller_thread_id",
    "scripts.test_codex_session_context.CodexSessionContextTests.test_json_output_is_machine_readable",
    "scripts.test_codex_session_context.CodexSessionContextTests.test_wrapper_surface_shells_into_python_helper"
  ],
  "scanner_existing": [
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_generic_negative_controls_do_not_trigger_blockers",
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_path_marker_is_masked_at_api_origin",
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_scanner_and_its_public_tests_are_generic_clean"
  ],
  "full_primary": [
    "scripts.test_codex_session_context",
    "scripts.test_contract_authority_provenance",
    "scripts.test_planveyor_review_range_init",
    "scripts.test_oss_release_scan"
  ],
  "fixture": [
    "scripts.test_codex_session_stats.CodexSessionStatsTimestampTests.test_local_json_kv_and_table_outputs_keep_utc_instants",
    "scripts.test_contract_authority_sessions.ContractAuthoritySessionTests.test_public_resume_wrappers_preserve_child_status_and_cleanup",
    "scripts.test_planveyor_bare_entrypoints.BareEntrypointsDoctorTests.test_collab_state_writer_keeps_legacy_sid_rollout_guard",
    "scripts.test_planveyor_bare_entrypoints.BareEntrypointsDoctorTests.test_collab_state_writer_expands_legacy_short_sid_before_rollout_lookup",
    "scripts.test_planveyor_bare_entrypoints.BareEntrypointsDoctorTests.test_collab_state_writer_rejects_missing_legacy_rollout_without_mutation",
    "scripts.test_planveyor_init_capture.InitCaptureTests.test_role_run_rejects_bad_or_changed_preflight_identity_before_child",
    "scripts.test_planveyor_init_capture.InitCaptureTests.test_role_run_control_markers_functional_safety_witness",
    "scripts.test_review_artifact_lint.ReviewArtifactLintTests.test_final_dual_lane_accepts_plan_resident_runner_session_metadata",
    "scripts.test_sibling_runbook.PublicSiblingTests"
  ],
  "contextual": [
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_template_copies_match_their_docs_sources_byte_for_byte",
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_delivered_docs_call_the_engine_only_through_the_facade",
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_delivered_code_blocks_do_not_start_with_bare_engine_functions",
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_delivered_docs_reference_only_delivered_or_explicit_engine_paths",
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_delivered_docs_do_not_offer_root_defaulting_helpers_directly",
    "scripts.test_sibling_contract_docs.SiblingContractDocsTest.test_delivered_files_carry_no_private_fingerprints",
    "scripts.test_consumer_contract.ConsumerContractNoticeTests",
    "scripts.test_doc_lint",
    "scripts.test_verify_suite.ScannerInputErrorTests",
    "scripts.test_verify_suite.MainExitCodeTests",
    "scripts.test_verify_suite.RendererTests",
    "scripts.test_verify_suite.InterpretTests",
    "scripts.test_verify_suite.ScopeAllKwargsTests"
  ],
  "terminal": [
    "scripts.test_plan_lint.CurrentReviewProofPreflightTests.test_terminal_immutable_review_is_not_reclassified_as_fresh_current_proof"
  ],
  "harness_focused": [
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_no_followups_with_memory_dump_only_fails",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_handled_state_with_memory_dump_only_fails",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_durable_backlog_and_canon_closure_pass",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_main_surfaces_harvest_memory_dump_failure",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_main_does_not_treat_playbook_as_harvest_receipt",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_guard_uses_product_repo_root_for_sibling_repo_files",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_cli_surfaces_sibling_repo_failure_for_explicit_roots",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_descoped_debt_missing_from_harvest_bundle_fails",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_descoped_debt_with_promoted_followup_passes"
  ],
  "harness_negative": [
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_no_followups_with_memory_dump_only_fails",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_handled_state_with_memory_dump_only_fails",
    "scripts.test_doc_lint.DocLintHarvestDurableCarrierTests.test_descoped_debt_missing_from_harvest_bundle_fails"
  ],
  "scanner_positive": [
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_s0_generic_gap_detection_and_masking",
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_renderers_and_api_mask_tokens",
    "scripts.test_oss_release_scan.OssReleaseScanTests.test_archive_manifest_metadata_is_scanned_and_masked"
  ]
}
```

## Proof commands
### Preconditions и безопасный stdout
Весь sequence выполняет Coder/Reviewer из current checkout. Значение `PYBIN` уже дано trusted launch; private absolute path не записывается. Shell environment ниже нужен source fixtures; global runtime/consumer configuration не меняется.

```zsh
export PYBIN
export PATH="${PYBIN%/*}:$PATH"
mkdir -p .tmp/provider_identifier_redaction/sandbox
export TMPDIR="$PWD/.tmp/provider_identifier_redaction/sandbox"
export TMPPREFIX="$TMPDIR/zsh"
export PYTHONDONTWRITEBYTECODE=1
```

### WIP continuation: existing test pinning → GREEN → весь proof

Initial writer/scanner/B1 RED→GREEN и memory-only A-Q1 baseline9/3 уже recorded в plan::Evidence и остаются historical witnesses. Их source bytes не rollback/reset/stash/clean-ятся. Current Owner B2 не поручает RED/source correction: Coder сначала добавляет approved subcase в единственный existing method, потом выполняет writer-green13 на frozen helpers.

Новый sequence: existing-test pinning → writer-green13 → harness-green9 → scanner-green6 → post-cleanup → all-green108/23/124/1. Writer-green13 можно повторить после readbacks без смены assertions; previous untouched-test GREEN не новое pinning. PRIVATE_ABI ниже — post-pinning gate: требует actual test-file delta в нужном method и unchanged55; до Coder это честная pending obligation, не Planner product GREEN.

Historical harness-baseline сохранён только как memory-loaded original module recipe: pinned Git blob/current physical-root __file__, production doc_lint.py baseline-identical, exact9/3 negative failures/errors0/skips0. Это existing bounded witness, не current phase-start/поручение исправлять harness заново. Bootstrap остаётся только в captured child: physical-root cwd, scripts/root sys.path, inherited PYTHONPATH удалён; facade/consumer environment и source imports не меняются.

```zsh
provider_phase=writer-green
"$PYBIN" -B - "$provider_phase" <<'PROOF'
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
text=Path("docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md").read_text()
g=json.loads(re.search(r"(?ms)^## Source proof selector groups\n.*?```json\n(.*?)\n```",text)[1])
phase=sys.argv[1]
assert phase in {"writer-green","scanner-green","harness-baseline","harness-green","all-green"}
expected_writers={"scripts/codex_session_context.py":"d79f44c379e7b696d2ce6511b0a2ac2d580924e577be402b99ac9fe6e834e9a0","scripts/review_range_scaffold_engine.py":"752f45b247d21f0a7e43318bf543cd80109d18b2d8fddbdfe35af9cf48a1c863"}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in expected_writers.items())
focused=g["harness_focused"] if phase.startswith("harness-") else (g["writer_new"]+g["writer_existing"] if phase.startswith("writer-") else g["scanner_positive"]+g["scanner_existing"])
groups={"focused":focused} if phase!="all-green" else {k:g[k] for k in ("full_primary","fixture","contextual","terminal")}
env={k:v for k,v in os.environ.items() if not k.startswith(("CODEX_","PLANVEYOR_","_PLANVEYOR_","ZCODE_")) and k not in {"ROLE","RUN_RECEIPT_PATH"}}
env.pop("PYTHONPATH",None)
env["PYBIN"]=sys.executable
root=Path.cwd().resolve()
assert sys.version_info[:2]==(3,12) and (root/"scripts/doc_lint.py").is_file()
assert Path(env["TMPDIR"]).resolve().is_relative_to(root) and Path(env["TMPDIR"]).is_dir()
bootstrap=r'''import sys
from pathlib import Path
root=Path.cwd().resolve(); scripts=root/"scripts"
sys.path[:]=[str(scripts),str(root),*(p for p in sys.path if Path(p or str(root)).resolve() not in {root,scripts})]
phase=sys.argv.pop(1)
if phase=="harness-baseline":
 import importlib,subprocess,types
 pin="3f5b2c1a903e92eea9551919a18e923eb4045a2e"
 def blob(path): return subprocess.check_output(["git","show",pin+":"+path],stderr=subprocess.PIPE)
 assert (scripts/"doc_lint.py").read_bytes()==blob("scripts/doc_lint.py")
 package=importlib.import_module("scripts")
 module=types.ModuleType("scripts.test_doc_lint")
 module.__file__=str(scripts/"test_doc_lint.py"); module.__package__="scripts"
 sys.modules[module.__name__]=module; setattr(package,"test_doc_lint",module)
 exec(compile(blob("scripts/test_doc_lint.py"),module.__file__,"exec"),module.__dict__)
import unittest
unittest.main(module=None)
'''
okay=True
for label,selectors in groups.items():
 r=subprocess.run([sys.executable,"-B","-c",bootstrap,phase,*selectors,"-v"],cwd=root,env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 s=r.stdout+"\n"+r.stderr
 runs=list(re.finditer(r"(?m)^Ran (\d+) tests? in ",s)); ran=runs[-1] if runs else None
 tail=s[ran.end():] if ran else ""
 counts={k:int(m[1]) if (m:=re.search(r"\b"+k+r"=(\d+)",tail)) else 0 for k in ("failures","errors","skipped")}
 names={m[2]+"."+m[1] if not m[2].endswith("."+m[1]) else m[2] for m in re.findall(r"(?m)^(FAIL|ERROR): ([A-Za-z_]\w*) \(([A-Za-z0-9_.]+)\)",s)}
 red=phase=="harness-baseline"
 valid=r.returncode==1 and counts["failures"]>0 and counts["errors"]==counts["skipped"]==0 if red else r.returncode==0 and not any(counts.values())
 if phase=="harness-baseline": valid=valid and names==set(g["harness_negative"]) and counts["failures"]==3
 expected_runs={"full_primary":108,"fixture":23,"contextual":124,"terminal":1}[label] if phase=="all-green" else (9 if phase.startswith("harness-") else (13 if phase.startswith("writer-") else 6))
 valid=valid and ran is not None and int(ran[1])==expected_runs
 print(json.dumps({"phase":phase,"group":label,"exit_code":r.returncode,"tests_run":int(ran[1]) if ran else None,**counts,"result":"PASS" if valid and ran else "FAIL"}))
 okay=okay and valid and ran is not None
raise SystemExit(0 if okay else 1)
PROOF
```

Raw stdout/stderr/traces остаются в memory, наружу только phase/group/rc/count/result. Любой failure/error/skip или wrong test count в GREEN — stop; baseline mode rc0 wrapper означает только expected historical harness RED. Test IDs/groups/order unchanged. Отменённые A-RQ2/old implementation phases не входят в allowset этого текущего recipe.

### Frozen private ABI / single-method scope readback

Этот post-pinning gate проверяет byte-frozen helpers/остальные55 targets и exact method boundary, а не требует изменения collection. Fixed immutable second-review payload используется только как authenticated preservation witness старых working bytes; current semantic authority — Owner/actual plan, current review verdict и selectors им не заменяются. Historical support bytes сохраняются после нового Reviewer rerun.

Original test-file SHA и outside-method/statement witnesses получены direct read current physical checkout до Coder, без provider values или хешей самих IDs. Новые exact-empty assertions/custom case добавляются как top-level statements после/между прежними тремя statements, сохраняя их ordered AST subsequence. Outside bytes/imports/прочие test methods unchanged. No-op old test file, новое имя/skip/decorator или другая mutation не закрывают pinning. Changed hash сам по себе не доказательство semantic assertions: Reviewer читает actual diff/CLI checks и выполняет тот же method/full groups.

```zsh
"$PYBIN" -B - <<'PRIVATE_ABI'
import ast,hashlib,json
from pathlib import Path
def main():
 sha=lambda b:hashlib.sha256(b).hexdigest()
 supports={
  "docs/code_reviews/assets/261115_1110_provider_identifier_redaction/reviewer_code_risk_20261115T160649Z.json":"980451067b6d98163c0933e5e8f5202b0bacffe7fb652bacc9e30d6c5685bfa5",
  "docs/code_reviews/assets/261115_1110_provider_identifier_redaction/reviewer_code_risk_20261115T183216Z.json":"64f41756cc7cb6ce336574bee6ebba6c3fab52960cfd5a834cfbb35acec4a074",
 }
 for p,h in supports.items(): assert sha(Path(p).read_bytes())==h
 fixed=json.loads(Path("docs/code_reviews/assets/261115_1110_provider_identifier_redaction/reviewer_code_risk_20261115T183216Z.json").read_text())["target_snapshot"]
 assert fixed["schema_version"]=="review_target_snapshot.v2"
 rows=fixed["files"]; assert len(rows)==56 and len({r["path"] for r in rows})==56
 draft=Path("docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md").read_text()
 import re
 meta=json.loads(re.search(r"(?ms)^## Meta .*?```json\n(.*?)\n```",draft)[1])["code_draft_meta"]
 assert meta["plan"]=="docs/plans/261115_1110_provider_identifier_redaction.md" and meta["deleted_paths"]==[]
 assert {r["path"] for r in rows}=={r["path"] for r in meta["targets"]}
 mutable="scripts/test_codex_session_context.py"
 assert next(r["sha256"] for r in rows if r["path"]==mutable)=="a8dc30b00aff5fb32816be3ca846681646a27d03aa5289dbaa66ff96bd952307"
 frozen=[r for r in rows if r["path"]!=mutable]; assert len(frozen)==55
 for r in frozen:
  p=Path(r["path"]); assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==r["sha256"]
  assert ("100755" if p.stat().st_mode & 0o100 else "100644")==r["git_mode"]
 raw=Path(mutable).read_bytes()
 assert sha(raw)!="a8dc30b00aff5fb32816be3ca846681646a27d03aa5289dbaa66ff96bd952307"
 tree=ast.parse(raw)
 classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="CodexSessionContextTests"]; assert len(classes)==1
 methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name=="test_markdown_preserves_na_metadata_and_redacted_idempotence"]; assert len(methods)==1
 method=methods[0]; assert not method.decorator_list
 lines=raw.splitlines(keepends=True)
 assert lines[method.lineno-1].strip()==b"def test_markdown_preserves_na_metadata_and_redacted_idempotence(self) -> None:"
 assert sha(b"".join(lines[:method.lineno-1]+lines[method.end_lineno:]))=="d94d583fd5e51f80d57e68fb8ae5b7316014292aaa150dbc94b23d25006ecd52"
 original=["d9ddd9aa8640190c7c21c80781bd28b9fc0384ebbf14b6f8d3501b93a5aa7c65","d145ea635561152a866a0a74f36d01e8826004a7ea822a1ecec7fe82958394a5","404ccc6a355290d7c0023da8e9ec15d83553db28300a8973a9d760c6b7d80b0a"]
 assert len(method.body)>len(original)
 current=iter(sha(ast.dump(n,include_attributes=False).encode()) for n in method.body)
 for h in original: assert any(x==h for x in current)
 print(json.dumps({"lane":"frozen_private_abi_single_method_scope","result":"PASS"}))
try: main()
except Exception: print(json.dumps({"lane":"frozen_private_abi_single_method_scope","result":"FAIL"})); raise SystemExit(1)
PRIVATE_ABI
```

### Byte-exact cleanup, direct hashes и whole-tree private-value readback
Запустить после cleanup и повторить Reviewer. `Cleanup proof constants` — frozen original file hashes/locations; baseline blobs читаются только в memory. Block не пишет файлы и не производит cleanup. Из baseline provider seeds строится разрешённый byte-exact результат, direct hash graph применяется topologically; сравнение запрещает любые лишние bytes/claims changes. Внешние references снова проверяются до widening; новые baseline tables этого draft — witnesses, не direct support assertions.

```zsh
"$PYBIN" -B - <<'CLEANUP'
from pathlib import Path
from hashlib import sha256
import json,re,subprocess,sys
def main():
 text=Path("docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md").read_text()
 spec=json.loads(re.search(r"(?ms)^## Cleanup proof constants\n.*?```json\n(.*?)\n```",text)[1])
 rows=spec["artifacts"]; pin=spec["baseline_commit"]
 old={r["path"]:subprocess.check_output(["git","show",pin+":"+r["path"]],stderr=subprocess.PIPE) for r in rows}
 hashes={p:sha256(b).hexdigest() for p,b in old.items()}
 assert len(old)==30 and all(hashes[r["path"]]==r["sha256"] for r in rows)
 deps={p:{q for q,h in hashes.items() if h.encode() in b} for p,b in old.items()}
 assert sum(b.count(hashes[q].encode()) for p,b in old.items() for q in deps[p])==29
 uuid=re.compile(rb"(?<![A-Za-z0-9_-])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![A-Za-z0-9_-])",re.I)
 cleaned={}; private=set(); changed=0
 for row in rows:
  p=row["path"]; lines=old[p].splitlines(keepends=True)
  for number,ordinals in row["uuid_ordinals"].items():
   i=int(number)-1; matches=list(uuid.finditer(lines[i])); assert max(ordinals)<=len(matches)
   for ordinal in sorted(ordinals,reverse=True):
    m=matches[ordinal-1]; private.add(m.group()); lines[i]=lines[i][:m.start()]+b"<REDACTED>"+lines[i][m.end():]; changed+=1
  cleaned[p]=b"".join(lines)
 expected={}; pending=set(old)
 while pending:
  ready=sorted(p for p in pending if not deps[p]&pending); assert ready
  for p in ready:
   b=cleaned[p]
   for q in deps[p]: b=b.replace(hashes[q].encode(),sha256(expected[q]).hexdigest().encode())
   expected[p]=b
  pending.difference_update(ready)
 bad=[p for p in old if Path(p).read_bytes()!=expected[p]]
 names=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"]).split(b"\0")
 remaining=[]
 for raw in names:
  if not raw: continue
  p=Path(raw.decode())
  if p.is_file() and any(v in p.read_bytes() for v in private): remaining.append(p.as_posix())
 safe=lambda paths:[uuid.sub(b"<REDACTED>",p.encode()).decode() for p in paths]
 print(json.dumps({"cleanup_files":len(old),"provider_replacements":changed,"direct_hash_occurrences":29,"unexpected_bytes_paths":safe(bad),"remaining_provider_paths":safe(remaining)}))
 assert changed==65 and not bad and not remaining
try: main()
except Exception: print("cleanup/readback: FAIL; raw content withheld"); raise SystemExit(1)
CLEANUP
```

### Fixture-only equality и AST invariance
Проверка ниже использует исходные literal values только в memory. Разрешённая новая expression — constants/tuple/list, строковые +/* или literal separator.join; новых helper calls/state нет. Путь AST до изменённой value остаётся тем же. Для sibling adapter проверяется embedded Python, затем остальные AST bytes/semantics внешней строки; assertions, test/class definitions и все прочие AST сохраняются. Сохранённые prefix/receipt relationships дополнительно проверяются actual 23 fixture tests, а не только AST.

```zsh
"$PYBIN" -B - <<'FIXTURES'
import ast,copy,operator,re,subprocess,sys
from pathlib import Path
PIN="3f5b2c1a903e92eea9551919a18e923eb4045a2e"
spots={"scripts/test_codex_session_stats.py":[19],"scripts/test_contract_authority_sessions.py":[554],"scripts/test_planveyor_bare_entrypoints.py":[1398,1418,1440],"scripts/test_planveyor_init_capture.py":[2269,3918,4010],"scripts/test_review_artifact_lint.py":[2846],"scripts/test_sibling_runbook.py":[281]}
def literal(n):
 if isinstance(n,ast.Constant) and isinstance(n.value,(str,int)): return n.value
 if isinstance(n,(ast.List,ast.Tuple)): return [literal(x) for x in n.elts]
 if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Mult)): return (operator.add if isinstance(n.op,ast.Add) else operator.mul)(literal(n.left),literal(n.right))
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="join" and len(n.args)==1 and not n.keywords: return literal(n.func.value).join(literal(n.args[0]))
 raise ValueError("not pure fixture assembly")
def routes(n,route=()):
 yield route,n
 for field,value in ast.iter_fields(n):
  if isinstance(value,ast.AST): yield from routes(value,route+((field,None),))
  elif isinstance(value,list):
   for i,x in enumerate(value):
    if isinstance(x,ast.AST): yield from routes(x,route+((field,i),))
def at(tree,route):
 for field,index in route:
  tree=getattr(tree,field); tree=tree if index is None else tree[index]
 return tree
def put(tree,route,value):
 parent=at(tree,route[:-1]); field,index=route[-1]
 if index is None: setattr(parent,field,value)
 else: getattr(parent,field)[index]=value
def main():
 checked=0
 for p,lines in spots.items():
  oldtext=subprocess.check_output(["git","show",PIN+":"+p],stderr=subprocess.PIPE).decode()
  before=ast.parse(oldtext); after=ast.parse(Path(p).read_text())
  for number in lines:
   found=[(r,n) for r,n in routes(before) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.lineno==number and (p.endswith("test_sibling_runbook.py") or re.fullmatch(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",n.value))]; assert len(found)==1
   route,old=found[0]; new=at(after,route)
   if p.endswith("test_sibling_runbook.py"):
    oldbody=old.value.split("<<'PY'\n",1)[1].split("\nPY",1)[0]; newbody=literal(new).split("<<'PY'\n",1)[1].split("\nPY",1)[0]
    ob=ast.parse(oldbody); nb=ast.parse(newbody)
    candidates=[(r,n.value) for r,n in routes(ob) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="sid" for t in n.targets)]; assert len(candidates)==1
    rr,ov=candidates[0]; assert literal(at(nb,rr).value)==literal(ov)
    at(nb,rr).value=copy.deepcopy(ov); assert ast.dump(ob)==ast.dump(nb)
    assert literal(new).split("<<'PY'\n",1)[0]==old.value.split("<<'PY'\n",1)[0] and literal(new).split("\nPY",1)[1]==old.value.split("\nPY",1)[1]
   else: assert literal(new)==old.value
   put(after,route,copy.deepcopy(old)); checked+=1
  assert ast.dump(before)==ast.dump(after)
 print("fixture-only equivalence: PASS; modules=6; contexts="+str(checked)); assert checked==10
try: main()
except Exception: print("fixture-only equivalence: FAIL; raw values withheld"); raise SystemExit(1)
FIXTURES
```

### Source policy, notice, composition и historical consumers
Синхронная правка SECURITY pair/stamp уже входит в сохранённый WIP. В Owner B2 pages/stamp и остальные55 targets read-only: повторяется check, stamp mutation не replay-ится. Existing `"$PYBIN" -B scripts/i18n_pairs.py stamp SECURITY.ru.md` — historical command исходного accepted policy edit, не текущий шаг; новая необходимость менять pair/stamp требует Architect до изменения единственного test-only slice. Planner stamp не выполняет. Source gate runner ниже сохраняет весь stdout/stderr subprocess только в memory и печатает lane/rc; любые rc≠0 запрещают GREEN. Этот readback и successful unittests обязательны оба.
```zsh
"$PYBIN" -B - <<'GATES'
import json,os,re,subprocess,sys
from pathlib import Path
text=Path("docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md").read_text()
spec=json.loads(re.search(r"(?ms)^## Cleanup proof constants\n.*?```json\n(.*?)\n```",text)[1])
plans=[r["path"] for r in spec["artifacts"] if r["path"].startswith("docs/plans/")]
reviews=[r["path"] for r in spec["artifacts"] if r["path"].startswith("docs/code_reviews/") and r["path"].endswith(".md")]
docs=["SECURITY.md","SECURITY.ru.md","docs/plans/README.md","docs/plans/_template.md","docs/code_drafts/_template.md","docs/rollout_packets/_template.md","copier_template/docs/plans/README.md","copier_template/docs/plans/_template.md","copier_template/docs/code_drafts/_template.md","copier_template/docs/rollout_packets/_template.md","docs/plans/261115_1110_provider_identifier_redaction.md","docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md"]
lanes={"i18n":[sys.executable,"-B","scripts/i18n_pairs.py","check","--strict"],
"historical_plan_source_compatibility":[sys.executable,"-B","scripts/plan_lint.py",*plans],
**{"historical_review_source_compatibility:"+Path(p).stem:[sys.executable,"-B","scripts/review_artifact_lint.py",p,"--origin-plan","docs/plans/"+Path(p).stem+".md"] for p in reviews},
"scoped_basic_hygiene":[sys.executable,"-B","scripts/doc_lint.py","--product-root",str(Path.cwd().resolve()),*[x for p in docs for x in ("--root",p)],"--check-basic-hygiene"],
"fast_composition":[sys.executable,"-B","scripts/run_test_shard.py","--check","--ci-profile","fast"],
"full_composition":[sys.executable,"-B","scripts/run_test_shard.py","--check","--ci-profile","full"],
"whole_tree_all_scope":[sys.executable,"-B","scripts/oss_release_scan.py","--root",".","--scope","all","--format","json","--fail-on","blocker"],
"whole_tree_canonical_make":["make","oss-release-scan"]}
okay=True
for label,cmd in lanes.items():
 r=subprocess.run(cmd,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 print(json.dumps({"lane":label,"exit_code":r.returncode}))
 okay=okay and r.returncode==0
raise SystemExit(0 if okay else 1)
GATES
```

Historical source lint здесь — validation текущего physical checkout, не control/oracle выбранного runtime и не замена current external plan gate. Seven historical states проверяются отдельно:
```zsh
"$PYBIN" -B - <<'TERMINAL'
import contextlib,importlib,io,json,re,sys
from pathlib import Path
def main():
 sys.path.insert(0,str(Path("scripts").resolve()))
 text=Path("docs/code_drafts/261115_1110_provider_identifier_redaction__code_draft.md").read_text()
 spec=json.loads(re.search(r"(?ms)^## Cleanup proof constants\n.*?```json\n(.*?)\n```",text)[1])
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  mod=importlib.import_module("plan_lint")
  results=[(r["path"],mod.preflight_current_review_proof(r["path"],project_root=Path.cwd()).state) for r in spec["artifacts"] if r["path"].startswith("docs/plans/")]
 print(json.dumps({"terminal_states":results})); assert len(results)==7 and all(s=="not_current" for _,s in results)
try: main()
except Exception: print("terminal compatibility: FAIL; raw diagnostics withheld"); raise SystemExit(1)
TERMINAL
```

### Четыре пары, notice semantic readback и новые own carriers
```zsh
"$PYBIN" -B - <<'CARRIERS'
import contextlib,importlib,io,json,re,sys
from pathlib import Path
def main():
 pairs=["docs/plans/README.md","docs/plans/_template.md","docs/code_drafts/_template.md","docs/rollout_packets/_template.md"]
 assert all(Path(p).read_bytes()==Path("copier_template",p).read_bytes() for p in pairs)
 n=json.loads(Path("docs/contract_notices/261115_1110_provider_identifier_redaction.json").read_text())
 assert set(n)=={"summary","contract_changes","engine_changes","sibling_actions","checks"} and n["engine_changes"]
 assert len(n["contract_changes"])>=2 and len(n["checks"])>=3
 # Reviewer дополнительно сверяет смысл checks с Notice contract ниже.
 stem="261115_1110_provider_identifier_redaction"
 own=[Path("docs/plans/"+stem+".md"),Path("docs/code_drafts/"+stem+"__code_draft.md"),Path("docs/contract_notices/"+stem+".json"),Path("docs/code_reviews/"+stem+".md")]
 own += sorted(Path("docs/code_reviews/assets",stem).glob("*.json"))
 sys.path.insert(0,str(Path("scripts").resolve()))
 with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
  scanner=importlib.import_module("oss_release_scan"); rules=scanner.load_marker_rules(Path.cwd()); findings=[]
  for p in own:
   if not p.exists(): continue
   for number,line in enumerate(p.read_text().splitlines(),1): findings.extend(scanner._line_findings(line,p.as_posix(),number,"all",rules))
 assert not [f for f in findings if f.severity=="blocker"]
 print(json.dumps({"byte_equal_pairs":4,"notice_shape":"PASS","own_carriers_scanned":sum(p.exists() for p in own),"blockers":0}))
try: main()
except Exception: print("carrier proof: FAIL; raw content withheld"); raise SystemExit(1)
CARRIERS
```

Это explicit existing line-scanner API readback own files до их попадания в Git inventory, без нового production input route и без staging. Он дополняет whole-tree tracked scan; после final exact-bundle admission canonical make scan повторяется по действительно tracked новым carriers. Future review/support не подделываются на стадии Coder; Reviewer проверяет фактические own artifacts до hashes и финального source scan.

### Control gates текущего плана
Только external facade; output захватывать так же, без raw fallback:
- `"$PLANVEYOR_RUNTIME_ROOT/bin/planveyor" --project "$PWD" planveyor_runtime_py plan_lint.py docs/plans/261115_1110_provider_identifier_redaction.md`.
- `"$PLANVEYOR_RUNTIME_ROOT/bin/planveyor" --project "$PWD" planveyor_runtime_py plan_status_oracle.py docs/plans/261115_1110_provider_identifier_redaction.md --json --manager-mode manager-collab`.
- `"$PLANVEYOR_RUNTIME_ROOT/bin/planveyor" --project "$PWD" planveyor_plan_bundle --scope-check docs/plans/261115_1110_provider_identifier_redaction.md` — genuine refinement с materialized live B2 review: strict exact inventory/integrity, matching56/deleted_paths=[] и derived binding обязательны. Первый preflight A-Q1 был historical; scope rc0 не acceptance/review GREEN. Final `--check` остаётся review/closeout truth после новой independent review, current_red до неё не waived.
- `git diff --check -- <literal56 targets>`; для untracked plan/draft/notice `git diff --check --no-index /dev/null <literal path>`: clean rc1 без diagnostics — файл отличается от пустого, whitespace findings не допускаются.

## Notice contract / будущая sibling validation
Final notice использует только пять existing fields. `engine_changes` непустой: masking tracked rendering и blocker provider_identifier. `contract_changes` отражает four pairs, policy/field-set/privacy boundary; `sibling_actions` требует отдельный локальный upgrade/adaptation, не объявляет доставку уже выполненной.
Минимум три содержательных `checks`: existing consumer doctor/doc lint; privacy-safe public helper readback с synthetic present identities и masked 3/3/2 fields плюс positive machine JSON; побайтное comparison literal four delivered paths со selected full source commit. Проверка количества строк не заменяет смысл review.

Ниже исполнимый образец для будущего sibling plan. Он НЕ запускается source roles. `SOURCE_COMMIT` и `ADOPTION_PLAN` обязан literal materialize-ить тот отдельный plan; guessed default/HEAD и несуществующий sibling не допускаются. `PLANVEYOR_RUNTIME_ROOT` — уже выбранный trusted runtime той же source version; actual current target задаёт тот plan. Missing inputs → stop, не installation repair.
```zsh
"$PYBIN" -B - <<'ADOPTION'
import json,os,re,subprocess,sys
from pathlib import Path
def main():
 root=Path(os.environ["PLANVEYOR_RUNTIME_ROOT"]); pin=os.environ["SOURCE_COMMIT"]; plan=os.environ["ADOPTION_PLAN"]
 assert re.fullmatch("[0-9a-f]{40}",pin) and Path(plan).is_file()
 assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],stderr=subprocess.PIPE).decode().strip()==pin
 facade=[str(root/"bin/planveyor"),"--project",str(Path.cwd())]
 for cmd in ("planveyor_consumer_doctor","planveyor_doc_lint"):
  r=subprocess.run(facade+[cmd],capture_output=True,text=True); assert r.returncode==0
 value="-".join(("f"*8,"e"*4,"4"+"d"*3,"8"+"c"*3,"b"*12))
 common=["planveyor_plan_provenance_context","--plan-path",plan,"--session-key","planner","--thread-id",value,"--parent-thread-id",value,"--session-sid",value]
 fields=["Thread ID","Parent thread ID","Session SID"]
 for section in ("plan","code-draft","packet"):
  r=subprocess.run(facade+common+["--section",section,"--format","markdown"],capture_output=True,text=True); assert r.returncode==0
  expected=fields if section!="packet" else [fields[0],fields[2]]
  assert re.findall(r"(?m)^- (Thread ID|Parent thread ID|Session SID):",r.stdout)==expected
  for field in expected: assert re.search(r"(?m)^- "+re.escape(field)+r":\s*`<REDACTED>`\s*$",r.stdout)
  assert value not in r.stdout and value not in r.stderr
 r=subprocess.run(facade+common+["--format","json"],capture_output=True,text=True); assert r.returncode==0
 data=json.loads(r.stdout); assert data["thread_id"]==value and data["session_sid"]==value
 paths=["docs/plans/README.md","docs/plans/_template.md","docs/code_drafts/_template.md","docs/rollout_packets/_template.md"]
 for p in paths:
  expected=subprocess.check_output(["git","-C",str(root),"show",pin+":copier_template/"+p],stderr=subprocess.PIPE)
  assert Path(p).read_bytes()==expected
 print("sibling adoption privacy/pairs: PASS; fields=3/3/2; pairs=4")
try: main()
except Exception: print("sibling adoption proof: FAIL; raw helper output withheld"); raise SystemExit(1)
ADOPTION
```

Engine unit tests, current-tree cleanup и make oss-release-scan остаются source-only DoD; notice не требует их установки в sibling.


## Review route
- `Primary artifact`: `docs/code_reviews/261115_1110_provider_identifier_redaction.md` — тот же single live review; historical cleanup reviews остаются targets.
- `Lane type`: current test-only contract/preservation review плюс прежний whole source outcome. B1 historical-fixed/R-Q1 closed; B2/current risk:R2 ещё red/open, Owner decision не подменяет Reviewer disposition.
- После actual Coder pinning/fresh full proof — independent risk/contracts lanes в том же live artifact, new immutable support/compact generation по lifecycle; оба прежних support bytes неизменны. Reviewer закрывает B2 по Owner/current proof, не реализует отменённую mechanics.
- Final exact-bundle truth — `planveyor_plan_bundle --check` после review. Scope inventory/old current GREEN/Planner syntax не acceptance. Проверить единственный method diff, private versus public assertions, unchanged55 и все initial cleanup/fixture/consumer/readback lanes.

## Steps / completion
1. Читать actual Owner B2 plan/этот aligned draft, exact56/deleted_paths=[]/validated N-A binding и immutable second-review byte witnesses. Snapshot source target hashes до edits; helpers и остальные55 paths untouched. Historical A-RQ2 либо old RED phases не execution authority; никаких reset/stash/clean/replay source.
2. Добавить только exact empty checks/custom-key subcase existing missing-value method, сохранить original three statements/loops и все assertions. Context/actual CLI JSON/KV private reason exact, public direct/CLI SID REDACTED в plan/code-draft/packet, metadata/cardinality и empty/five-role reasons exact. Ожидается GREEN current behavior, helper fix/новый RED не нужны.
3. Writer-green13, свежие harness-green9/scanner-green6; затем post-cleanup PRIVATE_ABI требует actual changed test file/неизменный outside-method/ordered old statements, frozen55 и оба old supports. Scope/semantic failure не чинить через helper change или weakening assertions: stop к Architect до widening.
4. Остальные post-cleanup recipes — original byte-exact30/provider65/keep62/hash9/29/14/order, fixtures6/10, i18n/notice/four pairs/historical consumers/terminal/composition/all-tree scans. Они подтверждают сохранённый WIP, не поручают cleanup/stamp/harness mutation.
5. All-green full_primary108/fixture23/contextual124/terminal1 при failures/errors/skips0; existing A-Q1 roots/traversal/negative/default/environment/CLI/main и source child bootstrap обязательны. Previous GREEN без нового test pinning не acceptance.
6. Safe paths/field names/rc/counts — в plan Evidence; raw diagnostic/private-value content остаётся только in-memory. Ready for Review лишь при всех mandatory current proof/readbacks. Independent Reviewer same-file closure B2 затем Architect native-existing acceptance; Planner завершает Ready for Coder, CENSOR dispatch отдельно Manager.

## Critical invariants / traps
- Current Coder delta — только missing-value method; helper body/private ABI/transport/restored/copy mechanics и остальные55 targets frozen. Отменённые A-RQ2 statements в dated review stamps ниже — history, не текущие Steps/permission.
- Custom missing SID REDACTED не ошибка по Owner; exact empty/five-role reasons обязательны. Safe marker equality не объявляется authenticated presence; broader prefix bypass запрещён прежним B1 contract.
- REDACTED сам по себе не доказывает root/passthrough: нужны positive synthetic JSON/KV assertions.
- Fresh masking не закрывает restored existing sections; отдельные existing-plan/existing-draft/copy cases обязательны.
- Blanket UUID finding или synthetic exemption нарушают finite grammar; path masking относится только к output.
- Source/Copier equality не доказывает поведение/adoption, mirror total=0 не заменяет четыре пары.
- Cleanup не меняет semantic evidence/history: требуется byte-exact expected transform без JSON reserialize.
- Source tests не аттестуют installed old runtime, hosted CI, публикацию, push или sibling adoption.
- Outer product_root без nested traversal/root qualification не доказывает positive guard; class-wide patch уничтожил бы distinct default/CLI coverage и запрещён.
- Canonical source sys.path принадлежит только captured Python child; исходный PYTHONPATH удаляется из его env, facade/consumer не получают source path exports.

## Review stamps (append-only)
- [2026-11-15 14:25 MSK] (Planner) Материализованы exact55 targets, safe provenance/ref, fresh cleanup/hash constants, fixture/ABI and primary/contextual proof. Actual implementation/cleanup/acceptance belongs to Coder/Reviewer; no semantic core edit.
- [2026-11-15 15:03 MSK] (Planner) Strict preflight: 55 targets/58 paths/0 issues, own derived ref valid; source/draft proof recipes синтаксически проверены, fixture locator smoke на unchanged baseline подтвердил десять contexts. Expected-after hashes — in-memory projection, не materialized cleanup. Actual declared unit suites/RED/GREEN и cleanup остаются последующим ролям.
- [2026-11-15 15:31 MSK] (Planner) Второй проход закрыл RED-validator false-accept: exact scanner failure set и writer machine-only controls; девять in-memory synthetic summaries прошли. Уточнены paired-wrapper boundary fixtures и independent copy seam. Все девять executable blocks синтаксически корректны; actual product RED/GREEN и cleanup не выполнялись.
- [2026-11-15 17:23 MSK] (Planner) A-Q1 in-place exact56 rewrite: один дополнительный scripts/test_doc_lint.py, пять local root contexts, real positive anti-noop traversal и untouched defaults/CLI/main. Current55 WIP сохранён. Baseline/current load-only9/9 и groups108/23/124/1 без loader errors,13 synthetic validator cases и9 executable blocks passed; actual test bodies/corrected GREEN не выполнялись. Новый strict preflight59 paths/0 issues и derived ref valid; после final write gates перечитываются. Baseline30 constants/hash mapping не менялись, destructive initial RED replay запрещён.
- [2026-11-15] (Planner) A-RQ2 in-place rewrite прежних56/deleted_paths=[] и derived N-A ref: четыре existing writer/test paths, internal single capture/public projection/strict selected-helper Markdown transport/legacy observer limits и actual rq2-red→rq2-green obligations.10 executable blocks/nested bootstrap syntax, load-only9/9 и108/23/124/1,26 synthetic summary cases и protected parser/KV/dataclass readback PASS. Source/test bodies/cleanup не менялись и actual new RED/GREEN не выполнялся. Current59 protected hashes/tracked733, original cleanup constants/direct mapping, fixture/A-Q1 sections, selectors и metadata unchanged. Same-file B2 остаётся current-red; scope-check inventory и Planner sanity не acceptance. Final lint/oracle/hygiene/privacy/preservation после последнего stamp/status; отдельный CENSOR вызывает Manager.
- [2026-11-15] (Planner) Отдельный post-handoff second opinion A-RQ2 уточнил allowed public2 против обязательных GREEN JSON/wrapper/stats/authority controls и место новых absence/collision assertions в required methods. One-capture GREEN control использует ordinary present fixture, не перехватывает новые public no-value failures. SECURITY/stamp command явно historical/read-only в этом cycle; текущие plan pointers согласованы с completed rewrite и новым rq2-red phase-start. Metadata/selector groups/executable predicates/четыре frozen sections/source WIP/review/support не менялись; actual Coder proof/new independent review остаются обязательными.
- [2026-11-16] (Planner) Owner B2 in-place alignment завершён: exact56/deleted_paths=[] и validated N-A ref неизменны; current contract только additional subcase/exact controls existing missing-value method, frozen helpers/остальные55/private ABI/source authority. Cancelled A-RQ2 executable chapter/phases удалены; прежние dated stamps выше — history. Current writer-green13/test-only pinning, fresh9/13/6/full108/23/124/1 и все прежние readbacks mandatory; B2 закрывает Reviewer.10 blocks/bootstrap syntax, load-only9/9 и108/23/124/1,20 synthetic protocol cases/55-source pre-pin witness PASS. Actual new test/source/full proof не выполнялись; post-pinning PRIVATE_ABI требует actual method delta и остаётся Coder obligation. Original4 sections/constants/mapping/selectors, source59/tracked733 и review/support bytes сохранены; final gates после последней записи, CENSOR отдельно Manager.
