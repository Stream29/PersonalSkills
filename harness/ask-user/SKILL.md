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
        // and fits only short direct replies. For decisions that must survive disconnects or turns, create
        // without `--wait`: exit 0 returns flat top-level JSON (`ask_id`, `resolved_event_id`, `revert_clock` —
        // no `ok`/`result`/`data` wrapper, unlike `agent`/`session`/`ask answer`; `ask get`/`list` also omit it),
        // and non-zero exit signals failure. Require non-empty `ask_id` without assuming an envelope; on parse
        // errors or unknown outcomes, reuse the printed ID or check `kodex ask get <ASK-ID>` /
        // `kodex ask list --agent <id>` and stop rather than duplicating an ask whose state stays unknown.
        // Rely on the tool's built-in Other branch for free-form input without duplicating it;
        // add an explicit free-form option only when the tool has no built-in Other branch.
        tool.invoke(questions)
    } else {
        `Ask in chat allowing free-form answers`(questions)
    }
}
```
