# Kanban Card Execution

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")

/** Only when explicitly assigned to implement this card. */
actual fun runExecutableTask(task: Task) {
    `Wait until all`(task.dependencies).`reach`(Phase.Done)
    var claimed = false
    try {
        task.withFlock {
            claimed = claimExecutableTask(task)
            if (claimed) runActiveTask(task)
        }
    } finally {
        if (claimed) syncBoardChanges(task) // Include Done or the last recoverable Active state.
    }
}

actual fun Task.isReady(): Boolean = phase == Phase.Executable && dependencies.all { it.phase == Phase.Done }

/** Hold one stable per-card flock, independent of phase path, from claim through execution. */
actual fun claimExecutableTask(task: Task): Boolean {
    if (!`Reload card and dependencies; verify uniqueness and authorization`(task) || !task.isReady()) return false
    task.moveTo(Phase.Active)
    `Record owner`(task)
    return true
}

/** Resume Active only under the same lock, by its owner or after explicit handoff. */
actual fun runActiveTask(task: Task) {
    // Advance /*PC*/ and save results before each code milestone. On interruption keep Active with the next step.
    // Children hold their own flocks and hand their board changes to the delivery owner.
    `Execute task.script and wait for child task.subtasks unless asked not to`(task)
    `Verify deliverables and required acceptance`(task)
    task.moveTo(Phase.Done)
}
```
