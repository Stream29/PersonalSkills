# Kanban Cards

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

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
    val gap = `Verify Task Script, subtasks, acceptance criteria and cited technical evidence are complete
        with no open, held, deferred or executor-assigned choices; project admission, same-version special
        approvals and enqueue basis (explicit user approval or matching direct-entry grant) are settled.
        Where project policy requires separate release, confirm consumers honor it before moving.
        Unfinished runtime dependencies and busy resources do not block. Return exact gap or null`(this, expectedVersion)
    if (gap != null) {
        `Record gap in Task State for the planning owner; keep phase and never mark success or archive`(this, gap)
        return gap
    }
    `Record real decisions, limits and enqueue basis (source, version, reason) in Task State`(this, expectedVersion)
    moveTo(Phase.Executable)
    `Record the move receipt in Task State`(this, expectedVersion)
    return null
}

// Single card: one lock-free prep and one short-flock save/enqueue; never wait for a user under lock.
actual suspend fun planAndEnqueue(task: Task) {
    if (task.phase !in setOf(Phase.Discussion, Phase.Planning)) return
    val prep = `Outside lock, snapshot task and recover prior answers and pending asks. Handle pauses and
        refusals first. Prepare scope, Task Script, subtasks, acceptance criteria and cited evidence;
        if settled, bundle missing route, special approvals and enqueue into one explicit question
        (plain enqueue never covers unapproved special changes); otherwise ask only for the needed route.
        Ask once via askUser without repeating pending asks`(task) { questions -> askUser(questions) }
    val gap = task.withFlock {
        if (`Card is not unique, phase changed, sole-writer ownership was lost, original snapshot differs, or unconsumed inputs arrived`(task, prep.snapshot))
            throw ReviewOutdated()
        val savedVersion = `Save same-version decisions, sources, pending ask or refusal and real limits in Task State`(task, prep)
        if (task.phase == Phase.Discussion && prep.routeConfirmed && !prep.pausedOrDeclined)
            task.moveTo(Phase.Planning)
        if (prep.pausedOrDeclined || prep.pending) return@withFlock null
        if (task.phase != Phase.Planning || !prep.settled) return@withFlock prep.gap
        task.enqueueSettled(savedVersion)
    }
    syncBoardChanges(task)
    if (gap != null)
        `Outside lock, hand gap to the original planning owner to continue without repeating questions`(task, gap)
}
```
