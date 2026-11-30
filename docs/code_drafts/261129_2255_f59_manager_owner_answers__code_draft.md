# Code draft: Manager ведёт план sibling с первого черновика

**Date:** 2026-11-30 14:14 +0300
**Cluster:** workflow
**Related plan:** `docs/plans/261129_2255_f59_manager_owner_answers.md`
**Author role:** Planner
**Status:** draft

## Meta (machine-readable JSON)
```json
{
  "code_draft_meta": {
    "plan": "docs/plans/261129_2255_f59_manager_owner_answers.md",
    "cluster": "workflow",
    "targets": [
      {
        "path": "copier_template/.agents/skills/planveyor-plan-draft/SKILL.md",
        "kind": "doc"
      },
      {
        "path": "copier_template/docs/README.md.jinja",
        "kind": "template"
      },
      {
        "path": "copier_template/docs/tools/prompts/manager_collab_pipeline.md",
        "kind": "doc"
      },
      {
        "path": "docs/contract_notices/261129_2255_f59_manager_owner_answers.json",
        "kind": "doc"
      },
      {
        "path": "docs/guides/launch-and-role-modes.md",
        "kind": "doc"
      },
      {
        "path": "docs/guides/launch-and-role-modes.ru.md",
        "kind": "doc"
      },
      {
        "path": "docs/guides/learn/sibling-lifecycle.md",
        "kind": "doc"
      },
      {
        "path": "docs/guides/learn/sibling-lifecycle.ru.md",
        "kind": "doc"
      },
      {
        "path": "docs/guides/stack-sibling.md",
        "kind": "doc"
      },
      {
        "path": "docs/guides/stack-sibling.ru.md",
        "kind": "doc"
      },
      {
        "path": "docs/tools/prompts/manager_collab_pipeline.md",
        "kind": "doc"
      },
      {
        "path": "scripts/planveyor.zsh",
        "kind": "sh"
      },
      {
        "path": "scripts/planveyor/role_runtime.zsh",
        "kind": "sh"
      },
      {
        "path": "scripts/sibling_runbook.py",
        "kind": "py"
      },
      {
        "path": "scripts/test_manager_custom_pipeline_prompt_contract.py",
        "kind": "py"
      },
      {
        "path": "scripts/test_sibling_contract_docs.py",
        "kind": "py"
      },
      {
        "path": "scripts/test_sibling_runbook.py",
        "kind": "py"
      },
      {
        "path": "skills/planveyor-plan-draft/SKILL.md",
        "kind": "doc"
      }
    ],
    "deleted_paths": [],
    "machine_authority_decision_ref": {
      "applicability": "required",
      "decision_id": "mad-261129-2255-f59-manager-owner-answers",
      "carrier_sha256": "5d95899ba6fdee6955d8a11abecc5b0b19de3f16e7bfc4ab29665e328136776f"
    }
  }
}
```

## Provenance / session context

- Source plan provenance: `docs/plans/261129_2255_f59_manager_owner_answers.md`
- Relation: `continued-here`
- Thread ID: `<REDACTED>`
- Parent thread ID: `N/A (why=not exposed by env, wrapper receipts, or session stats)`
- Session SID: `N/A (why=.planveyor.session.planner is missing or empty)`
- Launch surface: `unknown (why=no env, wrapper receipt, or session stats origin identified the launch surface)`
- Captured from: `env`
- Captured at: `2026-11-30T11:07:44Z`

## Purpose

Refined executable handoff F59/C1 при materialized partial diff. 18 exact targets и validated MAD ref сохранены; C1 меняет Planner-owned custody/failure/retention/proof contract, а не canonical writer или dev-contour. Частичная реализация и current AC3 regression не приняты. Coder реализует contract ниже; Planner только restamp-ит артефакты.

## C1 custody / guard / failure contract

Source of truth: `docs/plans/261129_2255_f59_manager_owner_answers.md#architect-решение-c1-custody-и-отказ`.

- **Решение и владелец:** `decision lifecycle` маршрута остаётся `frozen_confirmed` по Q1; этот технический protocol уточняет same-object removal, не меняя MAD, canonical writer или право dispatch. Architect выбирает custody/failure semantics; Planner переносит их в единственный code draft и restamp; Coder реализует в существующих трёх runtime targets. Новый runtime carrier — только локальный каталог `.planveyor.owner_answers.custody` в том же selected project root и на той же filesystem, внутри него максимум один `payload`: это временное владение прежним объектом, а не независимое сообщение/очередь. Каталог может остаться после сбоя; запрещено скрывать это под прежним «нового состояния нет».
- **Одна доставка и общий guard:** эксклюзивное создание приватного каталога с mode `0700` захватывает operation guard. Все product writers и destructive consumers общего `.planveyor.owner_answers`, включая manual setter и совместимые пути других ролей, обязаны соблюдать этот guard; их адресация и полномочия сохраняются. Writer держит guard до завершения exclusive-create/fsync; ack — до безопасного завершения/восстановления. Public file вместе с custody — одна логическая доставка. Уже существующий, orphan, malformed или symlink guard означает fail-closed/busy; нельзя его заменить, присвоить или автоматически очистить. Read остаётся наблюдателем: при обнаружении guard до/после чтения он отказывает без mutation; snapshot сам по себе не даёт владения.
- **Claim после canonical application:** child error или canonical-red не разрешают claim/removal. После зелёного canonical readback ack захватывает guard, проверяет текущий контекст и атомарно перемещает публичную directory entry в свежую приватную custody entry на той же filesystem. `rename` не является compare-and-swap: замена до claim может быть захвачена вместо captured объекта. Поэтому после claim обязательно проверить именно claimed regular object: прежние device/inode, исходные raw bytes/hash, project/plan/role/question-or-summary binding и applicable authority digest. Учесть изменение metadata самим rename/link; один прежний `ctime_ns` не является достаточным post-claim критерием. Несовпадение не разрешает удаление.
- **Удаление:** повторно подтвердить canonical application и устойчивость claimed объекта внутри принадлежащего операции namespace. Удалять разрешено только приватную custody entry проверенного captured объекта на успешном пути без mismatch/ошибки. F59 acknowledgement никогда не делает destructive unlink публичного pathname после observer. Replacement после claim остаётся под публичным именем; replacement, захваченный до claim, не удаляется и сохраняется по failure-retention правилам. Наблюдаемый конфликт даёт non-green stop. Guard удаляется только после завершённой безопасной операции и пустого приватного каталога; failure branch его не освобождает.
- **Failure retention / restore:** при mismatch/ошибке после claim сохранить claimed объект и guard. Для regular object допустимо дополнительно создать публичную ссылку на тот же inode только атомарной no-clobber операцией, например hard link с отказом `EEXIST`. Даже успешный link/readback не разрешает удалять приватную custody entry или guard в этой failure branch: публичное имя может быть повторно заменено после observer, и custody остаётся гарантией сохранности. Это по-прежнему один логический объект, а не две независимые доставки; возвращается non-green и busy до явного операторского разбора. Проверка `exists` перед заменяющим rename/replace и восстановление копией текста запрещены. Занятое публичное имя сохраняется вместе с custody; неподдерживаемый restore, non-regular объект или ошибка оставляют custody нетронутым и возвращают отказ. Exceptions/crash/SIGKILL могут оставить даже пустой guard: следующий writer/read/ack обязан остановиться. Нельзя считать отсутствие public file успехом, если есть custody; ack с captured token и исчезнувшим объектом без доказанного завершения тоже fail-closed. Повтор после canonical write с ещё существующим исходным pending вне retained failure guard не дублирует запись и проходит обычный claim/ack.
- **Граница владения:** runtime разрешает операции только со своим приватным namespace и не следует symlink. Product actors сериализуются общим guard; контролируемая замена/модификация публичного объекта до claim и замена публичного имени после claim входят в обязательные negative cases. Гарантия не предполагает атомарного conditional unlink по inode в публичном каталоге. Произвольная запись постороннего процесса в уже принадлежащий операции приватный namespace/открытый inode и power-loss durability filesystem не объявляются решёнными; это не основание пропускать current public-path race. Автоматического восстановления orphan custody, replay, переадресации или нового recovery command нет; разбор сохранённого отказа требует отдельного явного операторского действия вне F59 automatic lane.

## Reviewability preflight receipt

- `proof-path class`: checked-in repo-local helper.
- `mandatory primary lane`: цикл `sibling run → вопрос → sibling answer → sibling run` повторяется для двух последовательных QID одного выбранного плана; после первого ответа второй вопрос остаётся открытым, после второго план достигает `Architect draft`.
- `mandatory non-primary carrier / contextual lane`: ответ внутри TUI и подтверждённый переход по каноническому Q&A.
- `exact helper path + support files`: `scripts/sibling_runbook.py`, `scripts/planveyor.zsh`, `scripts/planveyor/role_runtime.zsh`, `docs/tools/prompts/manager_collab_pipeline.md`. Существующий `scripts/plan_status_oracle.py` читается для статуса, canonical Owner Q&A и подтверждения полномочий.
- `dependent tests / dependent docs / known consumer paths`: три writable test files из Changes и все 12 documentation/template/skill/notice targets из `code_draft_meta.targets`; read-only run-to-confirm inventory: `scripts/test_planveyor_init_capture.py`, `scripts/test_planveyor_trace_extractor.py`, `scripts/test_planveyor_bare_entrypoints.py`, `scripts/test_planveyor_router_merge_boundary.py`, `scripts/test_sibling_closeout.py`. Ни один из этих пяти contextual test files не становится mutable target; точные необходимые methods перечислены в Commands.
- `shared carrier inventory`: Python `handle_answer`/`owner_payload`/`write_owner_payload`/`pending_snapshot`/`acknowledge_owner_payload`; shell `planveyor_owner_answers_set`, `_planveyor_owner_answers_for`/consume/peek всех ролей, `planveyor_clear_owner_answers` и pending `PLAN_PATH` rewrite в `planveyor_decomposition_seed_promote`. Все product mutators одного public/custody pathname соблюдают C1 guard при прежних полномочиях/адресации. Direct Architect, CMD/TUI, source/Copier Manager prompts, две skill copies, доставляемый README, шесть guides, notice и три test targets согласованы. Oracle, пять mapped run-to-confirm test files и `scripts/test_shards.json` остаются read-only consumers.
- `preconditions / seed-discovery`: чистый runtime с текущим контрактом, одноразовый sibling, выбранный план `Architect initial draft`, два проверяемых вопроса и разрешённая сессия для живого прохода.
- `discovery-or-seed`: создать по одному одноразовому sibling для CMD и TUI, выбрать начальный план и зафиксировать два QID. Каждый последующий шаг того же прохода — `receipt-reuse-only`; потеря привязки завершает этот proof lane отказом, без пересоздания вопроса или подмены объекта.
- `stable identity fields`: `project_root`, `plan_path`, `role`, `question_or_summary_binding`, `pending_file_identity` из принятого Q1; для зарезервированного вопроса сохраняется текущий digest решения. Отдельные CMD/TUI fixture имеют собственную идентичность, внутри каждого прохода цепочка не меняется.
- `exact observer boundary / closure carrier`: до вызова роли сохранить идентичность и bytes pending объекта; после её завершения прочитать канонический Q&A того же плана и применимый `owner_confirmation`. Затем выполнить C1 exclusive guard → same-filesystem claim → post-claim identity/bytes/binding check → fresh canonical check → private-entry-only unlink. Дополнительный public observer без claim не закрывает final check/use race. Для summary без QID terminal sink — каноническая запись фактического Owner текста, связанная с исходным captured summary; QID не выдумывается. Один переход в `Architect draft` без этой записи не даёт acknowledgement. Architect может уточнить резюме по ответу, но canonical application должна сохранять связь с исходным snapshot. Вывод команды об успехе и транспортная доставка сами по себе не доказывают запись; closure — следующий канонический readback. При сбое/подмене сохраняются данные по C1 restore/retention contract, повтор не добавляет второй канонический ответ.
- `runtime-lineage preflight`: оба proof lanes используют чистый снимок принятого кандидата F59; runtime управления на `bbf11a7` не доказывает новую семантику. Несовпадение исполняемой ревизии возвращает подготовку runtime владельцу proof lane до классификации как дефекта продукта.
- `receipt retention class`: `.planveyor.owner_answers.custody/payload` и даже empty custody guard — retained private runtime state выбранного проекта после failure, не transient garbage и не второй inbox. Successful no-clobber restore-link не разрешает private unlink/guard release; автоматическая очистка/повтор/новый writer запрещены до отдельного явного операторского разбора. `.tmp/f59-proof/` хранит disposable fixtures/raw trace transient-only. Durable review evidence остаётся в единственном review `docs/code_reviews/261129_2255_f59_manager_owner_answers.md` и восьми explicit assets `docs/code_reviews/assets/261129_2255_f59_manager_owner_answers/`: `proof-manifest.json`, `cmd.calls.txt`, `cmd.states.md`, `tui.calls.txt`, `tui.states.md`, `dispatch-observations.md`, `targeted-tests.txt`, `doc-checks.txt`. Manifest связывает candidate commit/source hashes/modes, commands/input/stdout/stderr/rc, public/custody/guard readbacks, mutation witnesses и asset hashes. Private identity/raw bodies не переносятся в public copies без redaction.
- `reroute rule`: C1 остаётся current implementation blocker до нового actual AC3/custody proof. Этот restamp переносит Architect-owned contract, но не принимает partial diff. Red/unknown mandatory regression/CMD/TUI lane запрещает `Ready for Review`; intermediate green и cancelled rc130 не заменяют current result. Новый helper/schema/target/proof contour возвращается Architect. Автоматический recovery retained custody и F7/F13 остаются вне F59.
- `perceptual truth-source split`: structural/repo-backed carrier preferred — canonical Q&A, oracle и readback того же pending объекта; терминальное окно доказывает фактический ввод в TUI. Screenshot OCR/template matching/pixel search = debug-only; built-in LLM image reading по captured canonical artifact = bounded fallback. Повторный image fallback означает gap harness, не устойчивый proof lane.
- `concurrency proof boundary`: сохранить current C1 counterexample и проверять semantic windows, а не только число вызовов `pending_snapshot`: public replacement/byte change до claim; replacement после claim/final observer; claimed mismatch; occupied public name при restore (`EEXIST`); restore error; повторная public replacement после успешного restore-link/readback; retained/orphan/empty guard; collision второго writer. В restore-link case claimed inode/bytes и guard остаются в custody независимо от последующей смены public entry; failure path не удаляет private link. При отказе сравнить identity/bytes всех public/custody объектов и неизменность canonical записи; busy/orphan запрещает новую доставку/read/ack, public absence не даёт ложный success. Нормальный путь очищает только проверенный private объект и собственный пустой guard. Это bounded stale-instance/TOCTOU proof; unbounded stress, hostile mutation приватного inode и общее восстановление сессий не заявляются. Не закрытая race внутри этой границы остаётся blocker.
- `synthetic proof carrier`: disposable fixtures в существующем `scripts/test_sibling_runbook.py` и два transient sibling; checked-in sample corpus, historical backfill и новый launcher не требуются.
- `golden path`: N/A (why=используются public sibling commands из связанных руководств; отдельный source golden-path row F59 не объявлен).

### Receipt schema emitter inventory

Семейство — существующий `.planveyor.owner_answers`; это текст доставки, не новая authority schema. `TO` и `PLAN_PATH` сохраняются, question/summary binding и digest reserved decision обязательны для F59. Имена дополнительных wire keys выбирает Coder внутри этого envelope; semantic поля, singleton и failure behavior зафиксированы Q1.

| Producer / parser / consumer | Target decision | Проверяемая граница |
| --- | --- | --- |
| `scripts/sibling_runbook.py:handle_answer`, `owner_payload`, `show_plan`, `handle_upgrade` | writable target | Initial/reserved/summary только pending; обычный поздний QID пишет штатный Q&A. Подсказка ведёт в `run`, существующий объект не затирается. |
| `scripts/planveyor.zsh:planveyor_owner_answers_set`, `planveyor_clear_owner_answers`, `planveyor_decomposition_seed_promote` и `_planveyor_owner_answers_for`/consume/peek callers | writable target | Architect F59 получает bound payload с singleton/legacy guards; empty/duplicate header и forged body header отвергаются. C1 guard обязателен также для clear, pending-header rewrite и destructive consumers других ролей; retained guard не обходится. Обычные адресация/полномочия иных ролей сохраняются. |
| `scripts/planveyor/role_runtime.zsh:planveyor_arch_initial`, `planveyor_arch`, `planveyor_manager_collab_cmd`, `planveyor_manager_collab_tui` | writable target | Verbatim отдельно от управляющих полей; canonical acknowledgement и same-object removal после роли; direct Architect совместим. |
| source и Copier `docs/tools/prompts/manager_collab_pipeline.md` | writable targets | Oracle guards и открытый Q&A проверяются до bootstrap остальных ролей; limited Architect turn и fresh canonical readback. |
| две копии `planveyor-plan-draft/SKILL.md`, `copier_template/docs/README.md.jinja`, шесть guides и notice | writable targets | Согласованный операторский маршрут и upgrade action; не новые runtime writers. |
| `scripts/plan_status_oracle.py`, `scripts/consumer_contract.py:validate_notice`, `scripts/shared_docs_mirror_drift.py`, `README.md`, `copier_template/AGENTS.md.jinja` | read-only context: N/A (why=существующие Q&A/authority/notice/membership/policy contracts не меняются) | Реальный oracle/validator и retained policy checks, без локального альтернативного parser или legacy guess. |
| `scripts/test_sibling_runbook.py`, `scripts/test_sibling_contract_docs.py`, `scripts/test_manager_custom_pipeline_prompt_contract.py` | writable targets | Test matrix ниже; provider-free fixture не заменяет живую запись Architect. |
| `scripts/test_planveyor_init_capture.py`, `scripts/test_planveyor_trace_extractor.py`, `scripts/test_planveyor_bare_entrypoints.py`, `scripts/test_planveyor_router_merge_boundary.py`, `scripts/test_sibling_closeout.py`, `scripts/test_shards.json` | read-only context: N/A (why=init/log/root/closeout contracts и регистрация сохраняются) | Focused run-to-confirm methods из Commands, close-preview regression и `run_test_shard.py --check`; новые exact IDs не требуются. |

### Truth-host fixture matrix

| authoritative_host | derived_summary_field | green_case | missing_case | ambiguous_case | present_but_red_or_inconsistent_case | expected_fail_closed_verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Canonical Q&A выбранного plan и applicable `owner_confirmation` | owner Q&A / authority oracle readback, решение о продолжении Manager | Exact ответ записан один раз, binding прежний, reserved digest согласован | Нет plan/вопроса/summary или обязательного authority context | Duplicate header/QID/section, malformed Q&A | Child rc=0/«ответ применён», но canonical QID открыт, текст другой либо reserved confirmation не применён | Не ack/unlink, не продолжать downstream; pending сохранён, штатный non-green stop |
| Тот же regular pending file object и его captured bytes | read/ack result, факт потребления | Canonical result совпал и identity+bytes прежние; удаляется только этот объект | Объект исчез до acknowledgement | Symlink/non-regular/duplicate envelope/binding | Canonical result green, но файл подменён, изменён или относится к другому plan/project/role | Не удалять replacement и не переадресовывать ответ; явный отказ, новые bytes сохранены |

### C1 executable proof matrix (Planner restamp)

Source of truth — `Decisions → Architect решение C1: custody и отказ`, включая последний Architect CENSOR. Названный там `Ready for Planner` — входной handoff для этого restamp; текущий routing status живёт только в header плана. Исполняемый владелец — Coder, targets прежние. Основной regression host — существующий `OwnerAnswerTests.test_initial_answer_preserves_pending_payload`; public consumer assertions расширяют `PublicSiblingTests.test_answer_through_attested_facade_serializes_actual_question`. Новых test IDs не требуется. Проверяется semantic window с явным `mutation witness`, не прежнее число `pending_snapshot` calls: hook, который перестал срабатывать после рефакторинга, не даёт green.

| Case / observer window | Required outcome и доказательство |
| --- | --- |
| Normal guarded writer и successful ack | Guard создаётся эксклюзивно, mode 0700; writer держит его до exclusive-create/fsync. После canonical proof ack claim-ит entry на той же filesystem, сверяет claimed device/inode/raw bytes/hash/binding/digest и повторный canonical proof, удаляет только private payload и свой пустой guard. Успешный rename/link не должен ошибочно отвергаться из-за собственной metadata mutation/старого ctime. |
| Child error / canonical-red до claim | Нет claim/removal; pending и canonical bytes после контролируемого внешнего события сохранены. Transport rc0/status-only summary не заменяет canonical application. |
| Public replacement/byte change после последнего observer перед claim | Инъекция реально выполнена; post-claim проверка ловит захваченный replacement. Не удалять его; private payload и guard retained, non-green. No-clobber restore может добавить public link, но не разрешает failure cleanup. |
| Public replacement после claim / final public observer | Replacement остаётся под public именем, destructive unlink этого pathname отсутствует. Наблюдаемый conflict даёт non-green/retention; независимо от времени инъекции никакая последующая private операция не удаляет новый public объект. |
| Claimed mismatch или canonical drift после claim | Private payload/guard остаются. Ack не пишет/не откатывает canonical план; injected current bytes сохраняются. Сравнить private identity/raw hash и public outcome. |
| Restore при занятом public имени / EEXIST / неподдерживаемом link / ошибке | Public occupant не перезаписан, claimed object и guard нетронуты. Запрещены exists→replace/rename и текстовая копия как восстановление identity. |
| Successful no-clobber restore-link, затем повторная public replacement после link/readback | Даже до повторной подмены возврат non-green; private payload и guard retained. После подмены public entry private claimed inode/raw bytes по-прежнему сохранены. Public/private links одного inode — одна логическая доставка, не разрешение новому writer. |
| Empty/orphan/retained/malformed/symlink guard и public absence | Writer, delivery read, ack и destructive consumers fail-closed/busy без присвоения/очистки guard; даже empty guard блокирует. Post-crash fixture допустим в existing temp tests; managed roles не убиваются ради proof. |
| Captured token + missing object без completed-operation proof | Non-green, даже при canonical closed; убрать прежний unconditional absent→success shortcut. Повтор после canonical write с ещё существующим исходным pending идёт normal claim/ack без второй canonical записи. |
| Все shared mutators / readers | Guard-held и retained cases для public answer, manual owner-set, non-Architect consume/peek, clear и seed-promote pending-header rewrite; actual public facade/shell producer, protected pending/public/custody bytes до/после. Guard admission предшествует затрагивающей pending mutation; normal role routing/permissions не меняются. |

Ровно один private каталог `.planveyor.owner_answers.custody` с максимум одним `payload`; guard занят/не принадлежит операции — stop, не cleanup. После любой mismatch/error successful restore-link не превращается в normal success branch. Delivery read проверяет guard до/после наблюдения; read snapshot — не владение. Read-only dashboard/metrics являются диагностикой, не writer/dispatcher; их green не перекрывает retained failure. Против hostile mutation приватного namespace/inode тем же UID и power-loss durability proof не заявляется; current public-path race обязательно закрывается. Raw negative fixtures остаются private/transient, summary/witness/identity+hash observations входят в `targeted-tests.txt` и существующий manifest.

### Публичные terminal proof lanes

1. `discovery-or-seed`: из чистого candidate F59 создать `cmd-sibling` и `tui-sibling` в `.tmp/f59-proof/` штатным `sibling init` с synthetic fixture author. В каждом материализовать отдельный harmless plan из current template, `Architect initial draft`, `required_manager_mode=manager-collab`, два открытых Architect→Owner QID `Q101`/`Q102` и результат «после двух ответов только Architect draft; без product work». Соблюсти current plan lint/authority grammar; вопросы и ответы synthetic. Init, fixture и обычная подготовка разрешённой сессии выполняются только в disposable контуре; `.codex`/auth/global config не правятся.
2. До первого live вызова сохранить candidate/runtime identity, plan bytes и oracle, pointer, HEAD/index/status и role-log baseline. Source hashes/modes критических producers (`bin/planveyor`, три runtime targets, Manager prompt и `scripts/planveyor/session_init.zsh`) соответствуют candidate; `git status --porcelain` candidate пуст. Если кандидат не clean/не F59, proof не начинать. Frozen runtime управления остаётся без изменений.
3. CMD: выбрать fixture через `sibling plan <literal-path>`; выполнить `sibling run`, увидеть Q101/Q102 и возврат Owner без посторонних role calls. Выполнить `sibling answer Q101 --text 'F59 fixture answer one'`, сохранить pending identity/bytes и ещё открытый canonical Q101. Следующий `sibling run` доставляет ответ Architect: canonical Q101 closed ровно один раз, Q102 остаётся open, прежний pending удалён после этого readback. Повторить `answer Q102 --text 'F59 fixture answer two'` и `run`; измеряемый итог — первый captured canonical snapshot с обоими closed и `Architect draft`, без реализации и commit fixture. Все последующие шаги — `receipt-reuse-only` того же project/plan/question chain.
4. TUI: выбрать второй fixture, подготовить/проверить session штатным facade и одобрения по launch guide. В видимом standalone окне запустить `sibling tui`, ответить на Q101/Q102 внутри этого же окна, без отдельного `sibling architect`/ручной правки плана. После каждого ответа наблюдать canonical readback; после второго сохранить первый canonical `Architect draft` snapshot и завершить bounded fixture, не запуская product work. Сохранить фактический transcript, canonical состояния, policy и role-call observation. Скриншот не заменяет readback.
5. AC6: в trace каждого open-Q&A окна проверить fresh handles и reuse имеющегося Architect handle при втором вопросе; отсутствие bootstrap и semantic/CENSOR сообщений Planner/Coder/обеих Reviewer lanes подтверждается actual tool-call trace, а не final списком ролей. Нет нужного окна trace — proof unknown, acceptance блокируется. После canonical clean штатная status routing покрывается targeted regressions; дальнейшая реализация fixture не требуется. `.planveyor.collab.agent.<role>.log` — дополнительный identity/event readback, один он не доказывает отсутствие semantic send.
6. Capture использует standard primitives: видимый terminal recorder `script`, stdout/stderr files, `git`/`shasum`, public `planveyor_plan_status_oracle` и `sibling plan`. Новый временный JS/helper launcher и подставной live клиент не нужны. Сохранить raw transcript и rc, затем подготовить редактированные durable `cmd.calls.txt`/`cmd.states.md`, `tui.calls.txt`/`tui.states.md`, `dispatch-observations.md` и `proof-manifest.json`. State files содержат точные QID, synthetic answer, canonical occurrence count, status/authority и pending existence до/после; public copies скрывают private identity с объяснением. Нет live auth/видимого окна/trace — owning Coder blocker, не fake-sink replacement или automatic environment repair.
7. `measurement/stop boundary`: `Architect draft` — первый canonical proof snapshot после завершённого Architect хода, а не обещание нового runtime stop-status. После `clean` обычный Manager вправе продолжать; не добавлять ради fixture flag, pause mode или новый runtime guard. Весь fixture заранее ограничен этим измерением. Для консоли после сохранения canonical snapshot разрешена штатная остановка одного disposable `run` единственным SIGINT его process group по `docs/guides/stack-sibling.ru.md#остановить-run-и-продолжить-тот-же-план`; для TUI — штатная интерактивная остановка в том же видимом окне. Сохранить stop rc и post-stop readback, ничего не restamp-ить и не перезапускать автоматически. Ненулевой cancellation rc после доказанного canonical результата учитывается отдельно от product failure; cancellation до нужного readback не доказывает успех. Если target snapshot не пойман, результат lane unknown, статус задним числом не восстанавливается. AC6 относится только к фактическим open-Q&A окнам; обычные calls после canonical clean не являются нарушением этого invariant.

## Targeted changes (by file)

- `scripts/sibling_runbook.py`: существующие bound writer/read/ack получают общий guard, canonical-before-claim, post-claim identity/raw bytes/binding и fresh canonical proof. Normal success unlink только private entry; mismatch/error сохраняет private payload/guard даже при successful restore-link. Missing captured object без completed-operation proof не становится success.
- `scripts/planveyor.zsh`: manual setter, Architect read/ack bridge, consume/peek других ролей, `planveyor_clear_owner_answers` и pending PLAN_PATH rewrite `planveyor_decomposition_seed_promote` соблюдают тот же guard. Busy/orphan нельзя присвоить/очистить; normal role permissions и адресация сохраняются.
- `scripts/planveyor/role_runtime.zsh`: direct Architect/CMD/TUI вызывают действительные writer/read/ack producers и не превращают retained failure/busy в success или downstream dispatch; текущие mode/project/runtime/SID/policy guards сохранены.
- Source/Copier Manager prompt: current oracle, Architect-only open-Q&A admission, verbatim delivery и C1 acknowledgement/failure stop описывают один contract. Guard/custody не являются routing authority и не разрешают другим ролям обход open-Q&A.
- Шесть guides, две skill copies, `copier_template/docs/README.md.jinja` и notice: обновить все действующие инструкции на custody/retained busy, включая успешный restore-link, без automatic recovery/clear обещаний. Сохранить byte parity и i18n freshness.
- `docs/contract_notices/261129_2255_f59_manager_owner_answers.json`: текущий пятиключевой candidate уже существует. Синхронизировать C1 retention/upgrade guidance и проверить exact five-key schema; schema-valid bytes без C1 semantics не являются завершением.
- Три existing test targets: current C1 regression, semantic-window mutation witnesses, весь custody matrix и producer-backed facade consumers. Не добавлять checked-in helper/fixture corpus/shard targets; retained runtime path не становится code-draft target.

## Steps / dependency order

1. Прочитать актуальный Architect C1 и последний CENSOR в plan. Сопоставить current failing existing regression и partial acknowledgement code; old 12/12, rc130 и historical planning green не заменяют proof. Inventory/ref не переписывать.
2. Согласовать общий guard для всех product mutators и delivery readers прежнего public pathname. Normal writer держит guard до exclusive-create/fsync; busy/orphan/malformed/symlink/empty retained guard даёт bounded refusal без mutation/очистки.
3. После canonical application реализовать same-filesystem claim и post-claim verification captured object, затем fresh canonical proof и только private-entry normal successful cleanup. Observer snapshot, второй public stat и rename без post-claim verification не закрывают C1.
4. Реализовать failure retention: claimed object/guard остаются при mismatch/error. Optional no-clobber link того же inode не даёт private unlink/release даже после успешного readback; повторная public replacement не уничтожает retained private link. Никакого recovery/replay writer или второго inbox.
5. Синхронизировать прежние docs/delivery/notice targets; actor-facing stop/retention wording совпадает с runtime semantics, copy parity и i18n stamp после обеих языковых правок.
6. После реализации первым выполнить current C1 method из Commands, затем весь matrix внутри existing methods с mutation witnesses, затем remaining targeted suites/registration-only check. Любой relevant red/skip/unfinished run остаётся blocker; semantic-window tests не заменяются no-op hooks.
7. Подготовить новый clean candidate из exact 18 current targets с SHA/mode lineage и выполнить обе live terminal lanes. Negative failure fixtures и retained custody не смешивать с чистой seed chain positive CMD/TUI proof; новый seed допустим только для другого named scenario, не silent receipt-chain reset.
8. Сохранить восемь named durable assets, включая C1 before/after identities/hashes/retained state и actual completed test results; единственный current review + final strict bundle check закрывают review, scope rc0 не даёт green реализации.

## Tests

### Что написать / поправить

- Расширять существующие методы/subtests таблицы ниже. Новых test IDs и `scripts/test_shards.json` не требуется; `OwnerAnswerTests`/`PublicSiblingTests` выбраны целыми классами, остальные названные IDs уже зарегистрированы. В `PublicSiblingTests.setUpClass` явно доставить новый F59 notice в disposable candidate вместе с изменёнными producers, включая untracked source target; иначе clone одного HEAD не проверяет текущий bundle.
- Заменить подставное поле `confirmation` в authority regression полным валидным carrier с `owner_confirmation`. Добавить два открытых QID, ошибку между чтением и применением, повтор после canonical write и отказ на смену того же pending объекта. Для legacy payload проверить отказ с сохранением bytes, когда доказательством адресации служит только единственный текущий QID. Сравнить исходные plan/payload bytes и защищённые файлы в отказных случаях.
- Удержать `scripts/test_sibling_closeout.py` read-only для preview и `human_explicit`. Final notice имеет ровно `summary`, `contract_changes`, `engine_changes`, `sibling_actions`, `checks`; stub keys и `replace before Ready for Review` отсутствуют, существующий `validate_notice` принимает final bytes.
- Проверка общего промпта в `scripts/test_manager_custom_pipeline_prompt_contract.py` фиксирует чтение существующих oracle полей, порядок отказов и единственную условную ветку Architect. Ручной pipeline и другие роли сохраняют обычный стоп. Эта статическая проверка дополняет фактический dispatch и наблюдаемый Q&A.
- C1 cases из `concurrency proof boundary` добавить subtests в существующие выбранные методы `OwnerAnswerTests`/`PublicSiblingTests`; проверять реальные writer/read/ack, private-only destructive target, bytes+identity retention и отсутствие duplicate canonical writes. Сохранить воспроизведение final-observer race как ранний prerequisite; перенос hook на claim допускается только с сохранением исходного контрпримера по смыслу. Cancellation `rc=130`, старый 12/12 snapshot и syntax checks не закрывают новый matrix. Planner также фиксирует корректный repo-root invocation статического prompt test с его существующим import `scripts`, без нового helper/test target и без объявления import failure продуктовым C1.

| Existing test method / class | Требуемое изменение / assertion |
| --- | --- |
| `OwnerAnswerTests.test_initial_answer_preserves_pending_payload`, `test_multiple_questions_require_actual_id_without_mutation`, `test_initial_native_confirmation_does_not_invent_qid_or_status` | Initial Q101/Q102 и summary сохраняют только bound текст; до Architect plan byte-identical. Второй writer не затирает singleton. Поздний обычный QID сохраняет прежнюю прямую запись. |
| `OwnerAnswerTests.test_machine_authority_question_only_delivers_native_payload` | Реальный валидный frozen decision + `owner_confirmation.question_ref`, не старое `confirmation`; actual oracle подтверждает unresolved→Architect applied→confirmed. Fake `AnswerContext` без full authority readback не закрывает этот case. |
| `OwnerAnswerTests.test_actual_question_closes_and_preserves_verbatim_multiline_text`, `test_drift_during_input_refuses_without_overwriting_new_bytes`, `test_duplicate_sections_and_fenced_fake_question_do_not_mutate` | Multiline/header-like body не управляет envelope; actual bytes остаются прежними при malformed/stale/legacy/symlink, смене вопроса и duplicate envelope. Сохранять plan/pending bytes и protected inventory на отказах. |
| `PublicSiblingTests.test_answer_through_attested_facade_serializes_actual_question` | Public answer→Manager/direct Architect delivery: Q101 applied/Q102 open, второй цикл, pre-apply failure, rc0-but-canonical-red, replay без второй canonical записи, реальная смена identity/bytes в observer windows и непроверяемый legacy. Для summary без QID: canonical Owner text + source-summary binding дают acknowledgement, один status `Architect draft` без текста — отказ с pending intact. Fake native sink доказывает transport/ack guards, не live model или реальный collab dispatch. |
| `NativeSiblingCommitPolicyTests.test_tui_invalid_plan_session_and_foreign_receipts_are_effect_free` | Initial/open-Q&A становится positive admission subcase; malformed Q&A, wrong plan/mode/session/runtime/pending identity остаются effect-free negative cases. Нельзя удалить защитные проверки целиком ради green. |
| `NativeSiblingCommitPolicyTests.test_tui_cmd_architect_and_direct_policy_sequence_ignores_ambient`, `test_actual_architect_cold_init_and_reused_resume_get_current_human_policy` | Actual wrapper producers передают bound ответ/политику на fresh/reused receipt; direct Architect не consume-ит до canonical write; CMD human_explicit/TUI native_existing и ambient immunity сохраняются. Canonical-red/child-error не разрешают unlink. |
| `ManagerCustomPipelinePromptContractTest.test_collab_manager_names_oracle_owner_qna_fields`, `test_native_cold_explicit_plan_path_wins_over_cached_pointer` | Порядок guards→Q&A admission→Architect-only bootstrap/turn→fresh readback→ordinary clean route; explicit `MANAGER_CMD=run <PLAN_PATH>` без usable `.planveyor.planpath` связывает тот же plan, не cached path. Other manager/custom modes не получают blanket exception. |
| `SiblingContractDocsTest.test_public_human_runbook_keeps_explicit_commits_and_both_exchange_scenarios`, `test_sibling_tui_template_and_f12_keep_mode_and_row_contract`, `test_template_copies_match_their_docs_sources_byte_for_byte` | Все актуальные new-plan/upgrade/answer/TUI guide branches ведут через Manager; direct Architect указан совместимым. F12 historical/open row identity неизменна. Source/template parity и final notice exact five-key schema проверяются в том же writable test file. |

Negative matrix проходит actual writer/reader/ack через checked-in test file; synthetic sink может только записать заранее заданный canonical fixture result или смоделировать child failure. Он не подменяет Q&A/authority parser или same-object guard. Для AC6 static order + fake payload остаются дополняющими checks; фактическое отсутствие role bootstrap/send доказывают оба live traces.

## Critical invariants / traps / bypass paths

1. `Architect-only open-Q&A`: hook/test proof — наблюдаемый список bootstrap/semantic role events при fresh/reused handles; runtime proof — реальные CMD и TUI вопросы. Alternate surfaces: CMD, TUI, прямой Architect и поздний обычный QID; ни один из них не превращает pending текст в разрешение для других ролей.
2. `Same-object canonical consumption`: hook/test proof — current C1 matrix: shared guard/claim, public/private device/inode/raw bytes/binding, canonical proof, normal success cleanup и retained failure/restore-link. Runtime proof — Q101/Q102 применены по одному разу, public/custody/guard state зафиксирован. Alternate surfaces: reserved/summary/legacy, non-Architect mutators, manual clear, seed-promote rewrite, busy/orphan/empty guard, public replacement до/после claim и после restore readback.
3. `Mode/policy continuity`: hook/test proof — existing native policy/session и close preview regressions; runtime proof — выбранные CMD/TUI режимы сохраняют `human_explicit`/`native_existing`. Alternate surfaces: холодный запуск, повтор с существующими handles, foreign project/runtime/session и изменившийся pending объект.

- Existing baseline: oracle Q&A/authority, session/policy contracts, shared delivery mechanisms и controlled partial diff. C1 runtime state: `.planveyor.owner_answers.custody` с максимум одним payload; это retained logical delivery, не новый target/inbox/authority.
- Trap: successful no-clobber restore-link и canonical-green не разрешают failure private unlink/guard release; first completed operation и последующий missing-object ack — разные cases.
- Scope/proof boundary: shared product actors соблюдают guard, public-path replacement cases обязательны; hostile mutation собственного private namespace/inode тем же UID и power-loss durability не заявляются решёнными.

## Review route

- Primary artifact: `docs/code_reviews/261129_2255_f59_manager_owner_answers.md`
- Lane type: code review; один live route, F59 artifact пока не materialized.
- Восемь explicit assets из receipt materialize-ятся только по current фактическим results; historical green, cancelled suite и scope-check не подменяют live proof.

## Commands

Из постоянного worktree `work-planveyor`. Во всех командах используется доверенное окружение с Python 3.12.14 первым в `PATH`; единый direct spelling — `python3 -B`. `PYBIN` wrapper принадлежит движку и его private absolute path не переносится в project artifacts. Системный `TMPDIR` должен удовлетворять launch guide, автоматически окружение не чинить.

```zsh
PV_F59_PLAN=docs/plans/261129_2255_f59_manager_owner_answers.md
PV_F59_RUNTIME="$(cd ../planveyor && pwd -P)"
"$PV_F59_RUNTIME/bin/planveyor" --project "$PWD" planveyor_plan_lint "$PV_F59_PLAN"
"$PV_F59_RUNTIME/bin/planveyor" --project "$PWD" planveyor_plan_status_oracle --json --manager-mode manager-collab "$PV_F59_PLAN"
"$PV_F59_RUNTIME/bin/planveyor" --project "$PWD" planveyor_plan_bundle --scope-check "$PV_F59_PLAN"
```

Текущий refined C1 handoff при materialized diff использует `--scope-check` только для inventory/integrity; semantic lint, MAD/ref и остальные handoff gates сохраняются. Scope rc0 не закрывает current C1 regression. Команды `planveyor_manager_init`, `planveyor_manager_resume`, `planveyor_manager_collab_tui` с тем же `--project "$PWD"` описывают Owner запуск single-plan Manager в видимом терминале после fresh oracle; перед TUI применяется штатное разовое одобрение команд. Сам F59 уже ведёт текущий Manager: вложенный Manager из Planner/Coder роли не запускается. Отдельные disposable live fixtures ниже — обязательная проверка реализованного продукта, не второй управляющий процесс этого плана.

Локальные команды для будущего кандидата F59 из корня его чистого checkout при том же доверенном окружении Python 3.12; runtime управления на `bbf11a7` не заменяет этот cwd:

```zsh
python3 -B scripts/test_sibling_runbook.py OwnerAnswerTests.test_initial_answer_preserves_pending_payload -v
python3 -B scripts/test_sibling_runbook.py OwnerAnswerTests PublicSiblingTests -v
python3 -B scripts/test_sibling_runbook.py \
  NativeSiblingCommitPolicyTests.test_tui_invalid_plan_session_and_foreign_receipts_are_effect_free \
  NativeSiblingCommitPolicyTests.test_tui_cmd_architect_and_direct_policy_sequence_ignores_ambient \
  NativeSiblingCommitPolicyTests.test_actual_architect_cold_init_and_reused_resume_get_current_human_policy -v
python3 -B scripts/test_sibling_closeout.py \
  SiblingCloseoutTests.test_preview_and_declined_gates_have_no_status_index_or_history_effects -v
python3 -B scripts/test_sibling_contract_docs.py SiblingContractDocsTest -v
python3 -B scripts/test_manager_custom_pipeline_prompt_contract.py \
  ManagerCustomPipelinePromptContractTest.test_collab_manager_names_oracle_owner_qna_fields \
  ManagerCustomPipelinePromptContractTest.test_native_cold_explicit_plan_path_wins_over_cached_pointer -v
python3 -B scripts/test_planveyor_init_capture.py \
  InitCaptureTests.test_manager_public_native_collab_resume_tui_and_custom_status_surfaces -v
python3 -B scripts/test_planveyor_trace_extractor.py \
  PlanveyorTraceExtractorTests.test_extracts_run_receipts_collab_logs_and_review_artifacts -v
python3 -B scripts/test_planveyor_bare_entrypoints.py \
  BareEntrypointsDoctorTests.test_state_plan_and_owner_input_use_consumer_root \
  BareEntrypointsDoctorTests.test_role_session_root_failure_stops_before_init -v
python3 -B scripts/test_planveyor_router_merge_boundary.py \
  RouterMergeBoundaryTests.test_collab_explicit_run_path_precedes_stale_cached_plan \
  RouterMergeBoundaryTests.test_collab_tui_runtime_pin_guard_epilogue_preserves_manager_rc -v
python3 -B scripts/run_test_shard.py --check
python3 -B scripts/i18n_pairs.py stamp docs/guides/stack-sibling.ru.md
python3 -B scripts/i18n_pairs.py stamp docs/guides/launch-and-role-modes.ru.md
python3 -B scripts/i18n_pairs.py stamp docs/guides/learn/sibling-lifecycle.ru.md
python3 -B scripts/i18n_pairs.py check --strict
cmp docs/tools/prompts/manager_collab_pipeline.md copier_template/docs/tools/prompts/manager_collab_pipeline.md
cmp skills/planveyor-plan-draft/SKILL.md copier_template/.agents/skills/planveyor-plan-draft/SKILL.md
git diff --check
```

Stamp выполняется после завершения обеих языковых правок; strict check, паритет и targeted suites требуют rc=0 без relevant skip. `run_test_shard.py --check` делает discovery/точную регистрацию без запуска test bodies и CI. Новый test ID с незарегистрированным exact selector — blocker, не повод тихо расширять manifest scope. Code review дополнительно требует scoped doc lint и valid final notice; команды перечислены в code draft. Полный verify-full и CI не входят в этот bounded slice.

После синхронизации candidate notice с принятым contract, из physical Planveyor candidate root выполняются final notice и scoped doc checks:

```zsh
python3 -B -c 'import json,sys; from pathlib import Path; sys.path.insert(0,"scripts"); from consumer_contract import validate_notice; p="docs/contract_notices/261129_2255_f59_manager_owner_answers.json"; v=json.loads(Path(p).read_text(encoding="utf-8")); assert set(v)=={"summary","contract_changes","engine_changes","sibling_actions","checks"}; validate_notice(v,p)'
python3 -B scripts/doc_lint.py --check-basic-hygiene \
  --root docs/plans/261129_2255_f59_manager_owner_answers.md \
  --root docs/code_drafts/261129_2255_f59_manager_owner_answers__code_draft.md \
  --root docs/tools/prompts/manager_collab_pipeline.md \
  --root docs/guides/stack-sibling.md --root docs/guides/stack-sibling.ru.md \
  --root docs/guides/launch-and-role-modes.md --root docs/guides/launch-and-role-modes.ru.md \
  --root docs/guides/learn/sibling-lifecycle.md --root docs/guides/learn/sibling-lifecycle.ru.md \
  --root skills/planveyor-plan-draft/SKILL.md \
  --root copier_template/docs/tools/prompts/manager_collab_pipeline.md \
  --root copier_template/.agents/skills/planveyor-plan-draft/SKILL.md \
  --root copier_template/docs/README.md.jinja
```

Для live lanes candidate snapshot создаётся из всех 18 exact targets с проверкой source SHA-256/mode и fixture-only commit; его физический root — `.tmp/f59-proof/runtime`. Он должен быть чистым до `sibling init`. Снимок baseline `bbf11a7` без F59 не подходит. Coder сохраняет все выполненные команды подготовки в manifest; исходный worktree и управляющий runtime не коммитит ради snapshot. Видимая консоль из work-planveyor начинает transcript командой `script -q .tmp/f59-proof/raw/cmd.typescript /bin/zsh` (каталог raw сначала создать); для TUI — таким же вызовом с `tui.typescript`. Внутри открытой консоли перейти в соответствующий sibling. После материализации fixture plans из шага 1 receipt команды CMD из корня `cmd-sibling`:

```zsh
PV_F59_CANDIDATE="$(cd ../runtime && pwd -P)"
PV_F59_FIXTURE_PLAN=docs/plans/261129_2255_f59_fixture.md
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling plan "$PV_F59_FIXTURE_PLAN"
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling run
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling answer Q101 --text 'F59 fixture answer one'
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling run
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling answer Q102 --text 'F59 fixture answer two'
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling run
"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" planveyor_plan_status_oracle --json "$PV_F59_FIXTURE_PLAN"
```

В TUI fixture тот же выбор плана выполняется из `tui-sibling`, после штатной подготовки session/approval запускается `"$PV_F59_CANDIDATE/bin/planveyor" --project "$PWD" sibling tui`; два ответа вводятся в видимом окне. Readbacks и pending snapshots сохраняются в observer windows из receipt, при необходимости из второй видимой консоли, пока последний `run` ещё активен. Финальная строка oracle после команды — дополнительный post-stop snapshot; она не заменяет первый canonical `Architect draft` snapshot и не требует вернуть later status назад. `sibling close` используется в retained preview regression; live fixture не коммитит задачу. Остановка и её rc фиксируются отдельно по measurement/stop boundary, новый stop-status или runtime flag не вводится.

### Проверки планового артефакта при C1 refinement

Для текущего handoff обязательны external `plan_lint.py`, inventory-only `planveyor_plan_bundle --scope-check` и scoped direct `doc_lint.py` plan/code draft с `--check-basic-hygiene`. Все 18 targets materialized, notice — пятиключевой candidate, F59 review ещё planned. Ни scope rc0, ни schema-valid notice не принимают materialized implementation или красный C1. После исправления и review final truth — strict bundle `--check`; первый strict preflight исходного handoff не заменяет current proof.

## Notes for Coder

- C1 Architect-owned, его normal/failure boundary уже выбран. Новый helper/schema/target/proof contour требует нового repo-backed Architect route; текущий restamp не разрешает silent widening.
- Политики commit, frozen управляющий runtime, auth/profile, F7/F13/F60, CI/verify-full и публикация не меняются. Fixture-only commits не разрешают commit исходного worktree.
- Current notice — schema-shaped candidate, не path-tracking stub; синхронизировать C1 и подтвердить final schema/семантику до Ready for Review.
- При retained guard нельзя автоматически запускать второй answer/read/ack, clear, cleanup или recovery. Сохранить private evidence и bounded refusal, затем отдельное явное операторское решение вне automatic F59 lane.
- Общие labels/status/meta/ref читаются существующими helpers. Direct command spelling — `python3 -B` в trusted environment; private absolute PYBIN не переносится в project artifacts.

## Review stamps (append-only)

- [2026-11-30 13:02 +0300] (Planner) Seed прочитан и финализирован: 18 exact targets, full stateful receipt, emitter/truth-host inventory, named regressions, live capture и review route согласованы с plan. Это planning proof; runtime acceptance ещё не выполнялась.
- [2026-11-30 13:10 +0300] (Planner) Completion pass: mapped run-to-confirm inventory и exact methods добавлены без новых targets; receipt и Commands повторно синхронизированы с plan. Semantic core/ref, единственный review route и ограничение planned/live evidence сохранены.
- [2026-11-30 13:15 +0300] (Planner, second opinion) Уточнены summary terminal sink без QID и first-snapshot/stop boundary disposable CMD/TUI proof; canonical application и cancellation outcome разнесены, 18 targets и derived authority ref сохранены.
- [2026-11-30 14:14 +0300] (Planner, C1 restamp) Перенесён полный Architect C1 guard/custody/restore/failure-retention contract, включая retention после successful restore-link; shared clear/promotion/non-Architect mutators и semantic-window matrix явные. Metadata 18 targets/MAD ref сохранены. Product implementation/current regression и live proof не приняты этим planning stamp.
