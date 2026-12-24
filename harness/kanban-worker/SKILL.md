---
name: kanban-worker
description: Consume an authorized kanban Executable queue once or keep watching for arrivals. Recover active work and dispatch ready steps within delegation and resource limits.
---

# Kanban Worker

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../ask-user/SKILL.md")

// Explicit assignment only. Watching keeps the worker available; it never authorizes new claims.
suspend fun consumeExecutableQueue(board: Path, watch: Boolean = false) {
    val policy = `Reuse the agreed policy; confirm missing scope, arrivals, limits or delegation once via askUser`(board, watch)
    while (true) {
        val state = reconcileQueue(board, policy)
        // Do not wait for the queue to empty. Include finished child handoffs even after cards leave Active.
        val batch = `Collect this owner's saved milestones, blocks and completions, including pending handoffs
            on recovery or a changed grant. Skip unchanged waits and already delivered revisions`(state)
        if (batch.isNotEmpty()) syncBoardChanges(*batch)
        if (dispatchReadyWork(state, policy)) continue
        if (state.running.isEmpty()) {
            `Report changed outcomes and blockers`(state)
            if (!policy.watch) return
        }
        `Recheck board and running work after subscribing; wait for a relevant change only if unchanged`(board, state)
    }
}

private suspend fun reconcileQueue(board: Path, policy: DispatchPolicy): QueueState {
    `Apply user changes to admission, watch and execution independently`(policy)
    // Subscribe before reading. Keep one arrival watch through busy and idle periods when requested.
    // Reuse or rearm on wake; release owned subscriptions on stop, cancellation or failure.
    `Update subscriptions for in-flight work and requested arrivals`(board, policy)
    // Recover owned or handed-off Active cards under their flocks. Match agents and terminals
    // to script positions and actual results before retrying any uncertain operation.
    return `Reconcile cards, results, running operations and available resources`(board)
}

private suspend fun dispatchReadyWork(state: QueueState, policy: DispatchPolicy): Boolean {
    // Derive enabled steps from /*PC*/, dependencies and verified outputs, not a second queue.
    // A child result enables parent review, not automatic Done. Block only dependent steps.
    val frontier = `Find enabled steps of runActiveTask`(state.owned)
    // Even while watching, exclude out-of-scope arrivals, templates, resource-only cards and assigned children.
    val claims = if (policy.acceptsNewTasks)
        `Propose authorized queue claims`(state.queue.filter { it.isReady() }, policy)
    else emptySet()

    // Maximize safe parallelism without starvation. Check writes and resources against running
    // AND selected work. Split orthogonal edits into ephemeral worktrees; consolidate heavy
    // builds and serial verification in the primary checkout. Count cards and children together.
    // A waiting parent keeps its card lock but no execution slot or child resources.
    // Shortlist by scope before loading implementation context. For legacy cards,
    // infer missing boundaries from script and state. Unknown does not mean empty.
    val candidates = (frontier + claims) - state.running
    val batch = `Select compatible work by priority using effects and resources.
        Check workload and delegation against task state and policy`(candidates, state.running, state.resources, policy)
    // Give each child its own scope and required inputs. Recheck authorization
    // and conflicts before expanding effects or resource use.
    if (batch.isEmpty()) return false
    // claimExecutableTask under stable flock; retain through runActiveTask. Delegate only through
    // the parent script to a user-chosen agent (no default). Children own locks and specify
    // deliverables, dependencies, writes and resources. Release step resources on every exit.
    // Reconcile stale claims immediately. Contention alone is not progress: wait for a lock or state change.
    return `Start and track without a batch barrier; return whether work started or the snapshot went stale`(batch)
}
```
