---
name: ask-user
description: Use when asking questions or suggesting next steps.
---

# Ask User

```kotlin
// actual: SKILL.md
expect suspend fun askUser(questions: List<Question>): UserAnswer

actual suspend fun askUser(questions: List<Question>): UserAnswer {
    // An immediate answer can steer the turn. A note isn't a single-choice selection.
    `Show full context and referenced proposals before asking`()
    val tool = `Find a structured question tool (Kodex: kodex ask create)`()
        ?: return `Ask in chat allowing free text`(questions)
    // Use built-in Other if present; add free text only if missing. Resume pending asks, never duplicate.
    // Kodex: match command, exit and complete stdout, not version. Success requires exit 0 and
    // one matching JSON document (no mixed text, duplicate keys, nonfinite numbers or unknown outcome).
    // create --wait (short replies) and wait return native answers; never unwrap result.
    // Disconnect may withdraw the former only. For async create/get/list:
    //   Legacy: object for create/get, array for list. Any ok/result/error key forces strict parsing:
    //   exit 0: {ok:true,result:object} (list: result.items array);
    //   exit 1: {ok:false,error:{code,message,phase,outcome}}; syntax exits 2.
    //   Only error may add root_agent_id, agent_id, parent_agent_id, details[] of exactly {type,data}.
    //   Null opposite branch only for legacy ask answer/agent/session; no clock flags on new ask answer.
    // Async create alone requires nonblank ask_id and resolved_event_id. Save revert_clock,
    // await that exact event, then get the answer. On disconnect, malformed or uncertain result,
    // recover via `kodex ask get <ASK-ID>` or `kodex ask list --agent <id>`; if unsure stop, never resend.
    return tool.invoke(questions)
}
```
