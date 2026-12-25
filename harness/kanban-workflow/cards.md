# Kanban Cards

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")

// Reuse project task locations, or create /tmp/kanban-<topic> if absent.
// Seed Discussion cards with known scope. Refine it as planning progresses.
// Direct card edits also use syncBoardChanges at the handoff boundaries in delivery.md.

/** Edit kanban/Draft.md (standalone `---` marks a prompt boundary) only when explicitly asked. */
actual fun promoteDraftItem(draftFile: Path, item: DraftItem): Task {
    val task = `Create Task document with the known scope in`(Phase.Discussion, item.initialIntent)
    `Remove only promoted item from`(draftFile, item)
    syncBoardChanges(task) // Include only this item's removal from Draft.
    return task
}

// Single card: approval to enqueue is not permission to execute.
actual suspend fun planAndEnqueue(task: Task) {
    if (task.phase == Phase.Discussion) {
        syncBoardChanges(task)
        `Wait for user to confirm the route`(task)
        task.moveTo(Phase.Planning)
    }
    if (task.phase != Phase.Planning) return
    while (!task.isFullyPlanned || task.hasBlockers) {
        `Refine scope, script and subtasks with user intent; record decisions in Task State`(task)
    }

    // Unfinished execution dependencies gate Active, not admission to Executable.
    if (`User authorized enqueueing this plan`(task)) task.moveTo(Phase.Executable)
    syncBoardChanges(task)
}
```
