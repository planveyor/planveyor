# Process improvements backlog — 261115 1110 provider identifier redaction

**Date:** 2026-11-16 12:58 +0300
**Source ref:** `docs/plans/261115_1110_provider_identifier_redaction.md`
**Status:** Draft

Зачем этот файл: держать raw process-improvement suggestions отдельно от обычных follow-ups и канонических doc edits.

Правила:
- Truth surface = блоки `### PI-...` ниже; derived surfaces `index.md`, `deferred.md`, `promotion_surface.md` пересобираются helper'ом.
- Literal no-op `NO PROCESS IMPROVEMENTS — why: <reason_code>` не materialize-ится как backlog row.
- Wave 1 ограничен `collect + triage`: promotion paths фиксируются literal fields, но не auto-promote логикой.
- Owner-facing `urgency` хранится в existing `priority`; отдельное поле `urgency` не добавляется.
- Mature rows фиксируют non-`P?` `priority`, `target_canon_path`, `target_repo_scope`, `delivery_mode`, `execution_kind`, `execution_ref`, `delivery_refs`, `handled_ref`, `promoted_at`, `handled_at`.

## Suggestions (truth)
### PI-001
- status: `open`
- priority: `P?`
- role: `Architect`
- owner: `Architect`
- promotion_class: `canon_update`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/code_reviews/261115_1110_provider_identifier_redaction.md#B2`
- source_ref: `docs/plans/261115_1110_provider_identifier_redaction.md`
- symptom: `B2 потребовал нового Owner решения после проверки только empty/five-role missing cases: supported custom session key имел другой публичный результат при сохранённой private reason.`
- process_gap: `При формализации требования сохранить N/A не была заранее разделена допустимая область session keys, публичная representation policy и private JSON/KV ABI.`
- suggested_fix: `Через отдельный live carrier дополнить docs/code_drafts/_template.md условной матрицей writer acceptance: empty key, canonical roles и supported custom key; для каждого отдельно указать public missing/present representation, private equality и source-selection control. Допустимый overscrub согласовывать явно; не предписывать sidecar или новый parser.`
- created_at: `2026-11-16 12:42 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-002
- status: `open`
- priority: `P?`
- role: `Architect`
- owner: `Planner`
- promotion_class: `canon_update`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261115_1110_provider_identifier_redaction.md#architect-qa`
- source_ref: `docs/plans/261115_1110_provider_identifier_redaction.md`
- symptom: `При project-local TMPDIR production root inference выбирал source checkout вместо вложенного fixture; три negative assertions падали, а два positive пустых результата могли скрывать пропущенный guard.`
- process_gap: `Proof guidance не требует для root-sensitive positive fixtures подтвердить выбранный root, применимость semantic guard и фактический related-file traversal отдельно от expected empty findings.`
- suggested_fix: `Через отдельный live carrier добавить в docs/tools/verify_suite.md bounded root-sensitive fixture recipe: test-local root isolation, реальные negative assertions, positive anti-noop traversal и отдельные default/environment/CLI controls. Не менять production root inference, не mock-ить findings и не сокращать contextual suite.`
- created_at: `2026-11-16 12:42 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-003
- status: `open`
- priority: `P?`
- role: `Coder`
- owner: `Architect`
- promotion_class: `canon_update`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261115_1110_provider_identifier_redaction.md#commands`
- source_ref: `docs/plans/261115_1110_provider_identifier_redaction.md`
- symptom: `Для privacy RED/GREEN и baseline readbacks понадобились специальные capture recipes: raw stdout/stderr могли содержать provider identities, поэтому даже диагностика отказа оставалась только в памяти.`
- process_gap: `Общее правило docs/plans/README.md предлагает переносить длинные логи в snapshots или .tmp, но явно не отделяет вывод, сохранение которого запрещено принятым privacy contract.`
- suggested_fix: `Через отдельный live carrier добавить в docs/plans/README.md условное исключение для privacy-bearing proof: захватывать raw streams в памяти, публиковать только разрешённые paths/counts/rc/test IDs и применять тот же режим при отказе. Provenance очищать до durable write/hash по контракту carrier; immutable evidence задним числом не переписывать.`
- created_at: `2026-11-16 12:49 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-004
- status: `open`
- priority: `P?`
- role: `Reviewer`
- owner: `Architect`
- promotion_class: `routing_change`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261115_1110_provider_identifier_redaction.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261115_1110_provider_identifier_redaction.md`
- symptom: `При прежнем B2 oracle одновременно показывал Ready for Architect response и review_next_owner=Coder; Reviewer пришлось отдельно пояснять Architect-owned semantic triage.`
- process_gap: `Generic live_blocker fallback представлен как next_owner без явного ограничения; readback расходился с canonical status. Фактический ошибочный dispatch не подтверждён.`
- suggested_fix: `В отдельном live carrier согласовать existing oracle/Manager routing readback для Ready for Architect response плюс live_blocker: сохранить red state, использовать существующий canonical status/router и обозначить generic fallback без превращения Primary owner gap или Q&A prose в новую machine authority. Добавить regression и синхронное пояснение в review_route_and_receipt_canon.md.`
- created_at: `2026-11-16 12:58 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

## Notes
- Если suggestion уже promoted в live plan/canon/helper, triage helper должен обновить `status`, `target_canon_path`, `target_repo_scope`, `delivery_mode`, а не переписывать historical fields по памяти.
- `promoted`/`handled` rows должны хранить literal execution refs; `delivery_refs` допускает только `null` или `; `-separated literal refs.
- `triaged` rows требуют non-`P?` `priority`, literal target/delivery carrier и execution/delivery refs либо explicit `triage_note` decision.
- `deferred` rows должны хранить owner, reason/revisit trigger в `triage_note` и literal `delivery_refs` либо explicit null-delivery reason.
- `docs/followups/*` остаётся отдельной carrier family: process-improvement row не дублируется туда без отдельного явного follow-up decision.
