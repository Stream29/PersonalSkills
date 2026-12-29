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

// Sole Executable move path. Caller holds the original card's short flock; no nested locks or prompts.
// Returns the exact unmet gap, or null once moved with its receipt recorded.
internal fun Task.enqueueSettled(expectedVersion: String): String? {
    if (`Card is not unique, sole-writer ownership was lost, phase is not Planning, persisted reviewed version differs from expectedVersion, or unconsumed inputs arrived since the original snapshot`(this, expectedVersion))
        throw ReviewOutdated() // Read-only exit: never write a gap or sync after losing write ownership.
    val gap = `Require a settled script, subtasks, delivery conditions, any agreed
        acceptance plan and the technical premises for admission,
        with no open, held, deferred or executor-assigned choices; project admission, same-version special
        approvals and enqueue basis (explicit user approval or matching direct-entry grant) are settled.
        Where release is separate, establish from the settled design that its consumers honor that boundary.
        Unfinished runtime dependencies and busy resources do not block. Return exact gap or null`(this, expectedVersion)
    if (gap != null) {
        `Record gap in Task State for the planning owner; keep phase and never mark success or archive`(this, gap)
        return gap
    }
    `Record real decisions, limits and enqueue basis (source, version, reason) in Task State`(this, expectedVersion)
    moveTo(Phase.Executable)
    `Record the move receipt in Task State; if interrupted after the move, recover by stable filename, original version, intent and current phase instead of moving again`(this, expectedVersion)
    return null
}

// For single-card Planning, run planAndEnqueue(task) in planner.md in this conversation.
```
