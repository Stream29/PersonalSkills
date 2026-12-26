# Kanban Worker

```kotlin
@file:Import("execution.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

// Watching, grouping or enqueueing does not grant execution, Git, PR or release rights.
actual suspend fun consumeExecutableQueue(board: Path, watch: Boolean) {
    val mandate = `Resume the assignment; askUser only for missing scope, limits or delegation.
        On first scan include owned or handed-off Active cards and in-scope Executable roots,
        even if blocked. Exclude templates, resource markers and other owners' work.
        For one pass, save these filenames with the assignment; reuse them on recovery.
        Shortlist by scope; infer gaps from script and state. Honor project version, batch, review
        and release gates and the user's executor, model and effort on every dispatch or resume`(board, watch)
    // watch adds new goals from the project's Executable feed only. Stop-claiming still permits owned work.
    executeGoals(mandate)
}
```
