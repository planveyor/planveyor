# Process improvements backlog — 261129 2255 f59 manager owner answers

**Date:** 2026-12-01 02:45 +0300
**Source ref:** `docs/plans/261129_2255_f59_manager_owner_answers.md`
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
- promotion_class: `prompt_change`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md#coder-qa`
- source_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md`
- symptom: `C1 обнаружил потерю replacement между последним pending observer и pathname unlink; отдельный Architect CENSOR затем обнаружил аналогичное окно после restore-link/readback.`
- process_gap: `Stateful planning guidance требует identity и observer boundary, но недостаточно явно требует определить владение объектом и атомарную границу destructive mutation до executable handoff.`
- suggested_fix: `Через отдельный live non-terminal carrier уточнить docs/tools/prompts/architect_status_driven.md и docs/tools/prompts/planner_status_driven.md: для destructive same-object операций требовать конкретный mutation primitive, ownership boundary, normal/failure cleanup и проверяемые interleavings до и после последнего observer; повторный stat не считать доказательством атомарности. Сохранить существующие authority, scope и proof gates.`
- created_at: `2026-12-01 02:30 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-002
- status: `open`
- priority: `P?`
- role: `Coder`
- owner: `Architect`
- promotion_class: `prompt_change`
- target_canon_path: `null`
- target_repo_scope: `null`
- delivery_mode: `null`
- execution_kind: `null`
- execution_ref: `null`
- delivery_refs: `null`
- handled_ref: `null`
- promoted_at: `null`
- handled_at: `null`
- trigger_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md`
- symptom: `Часть current completion записей оказалась после heading Retrieval telemetry receipt, вне canonical Evidence; отдельный проход потребовался для закрепления AC-to-test closure в правильной секции.`
- process_gap: `Coder prompts требуют писать Evidence, но не задают точную границу вставки при наличии промежуточных top-level headings; вставка перед Review artifacts может попасть в другую секцию.`
- suggested_fix: `Через отдельный live non-terminal carrier уточнить Coder primary/CENSOR prompts: находить единственную секцию Evidence и добавлять запись перед ближайшим следующим top-level heading; перед handoff проверять, что новая запись действительно принадлежит Evidence. Сохранить append-only history и существующий strict harvest.`
- created_at: `2026-12-01 02:36 +0300`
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
- trigger_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md`
- symptom: `При C1 restamp plan_lint ошибочно распознал canonical ссылку docs/plans/README.md в routing paragraph как concrete child plan path; потребовалась замена locator на relative Markdown link без изменения решения.`
- process_gap: `legacy_child_graph_drift_line сочетает широкий CONCRETE_PLAN_PATH_RE с child-marker prose и не отличает canonical README citation от ссылки на child-plan artifact.`
- suggested_fix: `Через отдельный live non-terminal carrier уточнить классификацию canonical README citation в scripts/plan_lint.py и добавить bounded regression в scripts/test_plan_lint.py: ссылка на README в routing prose допустима, реальные child-plan references продолжают требовать существующий carrier. Сохранить scope-expansion и child-graph guards.`
- created_at: `2026-12-01 02:42 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

### PI-004
- status: `open`
- priority: `P?`
- role: `Reviewer`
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
- trigger_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md#evidence-chronological-append-only`
- source_ref: `docs/plans/261129_2255_f59_manager_owner_answers.md`
- symptom: `Literal hygiene command с существующим support filename reviewer_code_risk_20261201T015413+0300.json добавил в bundle несуществующий усечённый asset path; потребовалась коррекция review command.`
- process_gap: `ASSET_RE в scripts/planveyor.zsh допускает частичное совпадение пути до символа + и передаёт этот префикс в exact bundle как самостоятельный review_asset, хотя полный support ref допустим и подтверждён all-history manifest.`
- suggested_fix: `Через отдельный live non-terminal carrier исправить извлечение asset refs в scripts/planveyor.zsh: сохранять полный допустимый filename с + либо отвергать весь неподдерживаемый token, не создавая prefix path. Добавить regression в scripts/test_planveyor_plan_bundle.py для quoted command с timezone suffix и проверки отсутствия ложного усечённого member; сохранить path, symlink и hash guards.`
- created_at: `2026-12-01 02:45 +0300`
- triage_note: `auto-collected from memory-finalize general lane`

## Notes
- Если suggestion уже promoted в live plan/canon/helper, triage helper должен обновить `status`, `target_canon_path`, `target_repo_scope`, `delivery_mode`, а не переписывать historical fields по памяти.
- `promoted`/`handled` rows должны хранить literal execution refs; `delivery_refs` допускает только `null` или `; `-separated literal refs.
- `triaged` rows требуют non-`P?` `priority`, literal target/delivery carrier и execution/delivery refs либо explicit `triage_note` decision.
- `deferred` rows должны хранить owner, reason/revisit trigger в `triage_note` и literal `delivery_refs` либо explicit null-delivery reason.
- `docs/followups/*` остаётся отдельной carrier family: process-improvement row не дублируется туда без отдельного явного follow-up decision.
