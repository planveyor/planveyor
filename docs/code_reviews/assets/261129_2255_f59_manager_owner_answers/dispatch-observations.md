# Наблюдение actual dispatch

Primary source: actual native rollout function/custom tool-call rows и typed `SubAgentActivity`; role logs — дополнительный readback. Из raw извлечены только tool calls/results и typed activity, без hidden reasoning. Private IDs заменены устойчивыми псевдонимами.

| Window | Actual observation | Outcome |
| --- | --- | --- |
| Manager bootstrap до CMD/TUI business header | Read-only support BootstrapSupport-A / BootstrapSupport-T | Не canonical role bootstrap и завершён до business windows |
| CMD run0, Q101/Q102 open, no pending | Нет canonical spawn/followup/send | Owner return, rc=0 |
| CMD run1, Q101/Q102 open | Fresh Architect-A bootstrap, затем Q101 turn | Только Architect; Q102 остаётся open |
| CMD run2, Q102 open | Первый liveness read пуст; same-name spawn rejected already exists; followup bootstrap оживил existing Architect-A, затем Q102 turn | Typed thread identity совпадает с run1; новый thread не создан |
| TUI initial open | Fresh Architect-T bootstrap, затем initial discussion | Только Architect, вопросы показаны в этом окне |
| TUI Q101/Q102 answer turns | Два followup на прежний Architect-T | Тот же actual thread, две canonical записи ровно по одному разу, clean Architect draft |

Во всех actual open-Q&A windows canonical outbound targets ограничены Architect-A или Architect-T. Planner/Coder/обе Reviewer lanes не bootstrap-ились и не получали semantic messages. CENSOR dispatch/receipt helper calls=0; child Architect CENSOR command calls=0. Actual обычный clean routing/policy проверен отдельно retained native regressions; product continuation fixture после measurement не запускался.

Точный read-only контекст TUI: Manager один раз прочитал `architect_censor.md` при открытом Q102. Этот read отражён в `tui.calls.txt` и raw trace; он не выдаётся за нулевой prompt-read count. Последующий persistent Architect turn читает `architect_draft_discussion.md`, сохраняет Q102, делает draft/lint/oracle и завершается без CENSOR execution. CMD helper/prompt-read CENSOR count=0.

Root control headers: CMD cmd/human_explicit, TUI tui/native_existing; actual TUI settings on-request/user. Native storage шифрует message bodies: literal child-message headers не реконструировались из ciphertext. Наблюдаемые target/type/count/thread/time и child execution trace — actual proof; header/body transport отдельно закрыт provider-free native selectors.

AC6 подтверждён fresh/reused Architect windows в обеих live lanes и retained ordinary clean-path regressions. Это primary Coder proof; последующий independent CENSOR/Reviewer verdict ещё не выполнялся.
