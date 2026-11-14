# Process improvements backlog — 261113 2345 packet template drift

**Date:** 2026-11-14 03:16 +0300
**Source ref:** `docs/plans/261113_2345_packet_template_drift.md`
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
- trigger_ref: `docs/plans/261113_2345_packet_template_drift.md#architect-qa`
- source_ref: `docs/plans/261113_2345_packet_template_drift.md`
- symptom: `При A-Q1 расширение bundle с семи до восьми targets потребовало отдельно обосновать обычный Planner cycle и отклонение planning-contour escalation.`
- process_gap: `README направляет real scope expansion в новый Planner cycle, а status-driven prompt связывает accepted scope-expansion route с successor и Superseded; различие двух случаев недостаточно явно.`
- suggested_fix: `Через отдельный live plan согласовать README и Architect prompt: различить bounded ordinary contract rewrite, переход в другой planning contour и same-contract reroute; сохранить Architect triage, явное разрешение carrier, обязательные proof lanes и fresh Planner preflight.`
- created_at: `2026-11-14 03:09 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-002
- status: `open`
- priority: `P?`
- role: `Coder`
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
- trigger_ref: `docs/plans/261113_2345_packet_template_drift.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261113_2345_packet_template_drift.md`
- symptom: `В раннем no-write contract проверялось отсутствие каталога, который fixture уже создавала для шаблона; Planner CENSOR уточнил проверку до конкретного output packet.`
- process_gap: `Общая proof guidance не отделяет fixture-created artifacts от ожидаемых побочных эффектов проверяемой команды.`
- suggested_fix: `Через отдельный live carrier добавить в docs/code_drafts/_template.md условную памятку: для no-write/dry-run назвать подготовленные fixture artifacts и конкретный output carrier, проверять отсутствие результата или неизменность входа, сохраняя допустимое существование родительского каталога.`
- created_at: `2026-11-14 03:13 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-003
- status: `open`
- priority: `P?`
- role: `Planner`
- owner: `Architect`
- promotion_class: `helper_change`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261113_2345_packet_template_drift.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261113_2345_packet_template_drift.md`
- symptom: `В Planner finalize plan_lint отверг отрицательную формулировку об отсутствии дочернего графа; равнозначная переформулировка прошла gate без изменения решения.`
- process_gap: `LEGACY_CHILD_GRAPH_DRIFT_RE в scripts/plan_lint.py распознаёт literal signal без различения явного отрицания и требования graph, создавая ложный pre-Coder blocker.`
- suggested_fix: `Через отдельный live plan уточнить распознавание явно отрицательных формулировок и добавить парные regressions: отсутствие graph допускается, реальные child references и split_required=true остаются fail-closed. Не вводить blanket suppression detector.`
- created_at: `2026-11-14 03:16 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

## Notes
- Если suggestion уже promoted в live plan/canon/helper, triage helper должен обновить `status`, `target_canon_path`, `target_repo_scope`, `delivery_mode`, а не переписывать historical fields по памяти.
- `promoted`/`handled` rows должны хранить literal execution refs; `delivery_refs` допускает только `null` или `; `-separated literal refs.
- `triaged` rows требуют non-`P?` `priority`, literal target/delivery carrier и execution/delivery refs либо explicit `triage_note` decision.
- `deferred` rows должны хранить owner, reason/revisit trigger в `triage_note` и literal `delivery_refs` либо explicit null-delivery reason.
- `docs/followups/*` остаётся отдельной carrier family: process-improvement row не дублируется туда без отдельного явного follow-up decision.
