# Kanban Worker

```kotlin
@file:Import("execution.md")

actual suspend fun consumeExecutableQueue(board: Path, watch: Boolean) {
    val mandate = `Resume the assigned mandate; return missing scope or delegation via the original task handoff (use ask/throw only for real blockers, never submit to an ancestor) without stopping unaffected work.
        On first scan include owned or handed-off Active cards and in-scope Executable roots,
        even if blocked. Exclude templates, resource markers and other owners' work.
        For one pass, save these filenames with the assignment; reuse them on recovery.
        Shortlist by scope; infer gaps from script and state. Honor applicable project version, batch
        and release constraints (treat an unmet required review as a blocker, not permission to launch it),
        and the user's executor, model and effort on every dispatch or resume`(board, watch)
    // watch adds new goals from the project's Executable feed only. Stop-claiming still permits owned work.
    // With backlog and zero in-flight work, never wait passively on failed, archived or unowned predecessors;
    // escalate via the original handoff (no resend/self-decision) and re-check independent settled steps.
    executeGoals(mandate)
}
```
