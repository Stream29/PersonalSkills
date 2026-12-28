---
name: ask-user
description: Use when asking questions or suggesting next steps.
---

# Ask User

```kotlin
// actual: SKILL.md
expect suspend fun askUser(questions: List<Question>): UserAnswer

/** Use for both clarifying questions and offering choices for suggested next steps. */
actual suspend fun askUser(questions: List<Question>): UserAnswer {
    // A pending receipt suspends this call. Resume with the answer to that same question, never a
    // duplicate ask. For a single choice, answer.choice is the explicit selection, not a free-form note.
    // Emit the full background, context, and any referenced proposals to the user BEFORE invoking a question tool
    // (never defer the explanation until after `kodex ask create` returns, as an immediate user reply steers the turn).
    `Ensure the background, context, and any referenced proposals are already visible to the user before asking`()

    val tool = `Find available structured question tool (e.g. kodex ask create, ask_question, request_user_input, ask_user)`()
    return if (tool != null) {
        // In Kodex CLI, `--wait` ties an unanswered ask to the CLI stream (disconnect attempts withdrawal)
        // and fits only short direct replies. Classify Kodex CLI receipts strictly by command, this call's
        // actual exit code, and complete stdout — never guess by target version.
        // Synchronous `kodex ask create --wait` and `kodex ask wait` return the native answer JSON directly
        // on exit 0 (do not unwrap `result`, even if the answer payload contains `result`); a disconnect on
        // `ask create --wait` may withdraw an unanswered ask, whereas `ask wait` is passive and never withdraws.
        // Async `kodex ask create` (without `--wait`), `kodex ask get`, and `kodex ask list` return either:
        // - legacy flat JSON (`create`/`get`: object; `list`: array), or
        // - a strict single-document operation envelope (`ok:true` with `result` object for `create`/`get`
        //   or `result.items` array for `list`; exit 1 with `ok:false` and `error` requiring
        //   `{code,message,phase,outcome}` and allowing only optional `{root_agent_id,agent_id,parent_agent_id,details}`;
        //   syntax errors exit 2).
        // Root envelope keys must be strictly boolean `ok` and exactly one branch (`result` or `error`),
        // with no `null` opposite-branch placeholder and no extra root keys; `error` allows only the optional
        // keys listed above (legacy `0.21.2` `CliOperationFailure` omits `details`), and `details[]` items
        // hold strictly `{type,data}` with no extra keys. On async `create`/`get`/`list`, if any
        // envelope key (`ok`, `result`, `error`) appears, never fall back to flat parsing. Accept success only
        // on exit 0 with strictly one valid JSON document (no duplicate keys, non-finite numbers, or mixed text)
        // matching the command's shape.
        // Async `ask create` requires non-blank strings `ask_id` and `resolved_event_id`; record the returned
        // `revert_clock` and wait on that exact `resolved_event_id`. Do not apply creation's field checks to
        // historical entries from `ask get`/`list` (answered legacy or forked entries may omit event IDs).
        // Tolerance for an envelope with a `null` opposite branch applies only to legacy `ask answer`, `agent`,
        // and `session` commands; new `kodex ask answer` omits clock flags.
        // Never treat non-zero exit, syntax errors, mixed output, duplicate keys, disconnects, or
        // `outcome: "unknown"` as success; never swallow the exit code or resend. On parse errors, disconnects,
        // or unknown outcomes, reuse any known `ask_id` via `kodex ask get <ASK-ID>` or check
        // `kodex ask list --agent <id>`, and stop rather than duplicating an ask whose state stays unknown.
        // Rely on the tool's built-in Other branch for free-form input without duplicating it;
        // add an explicit free-form option only when the tool has no built-in Other branch.
        tool.invoke(questions)
    } else {
        `Ask in chat allowing free-form answers`(questions)
    }
}
```
