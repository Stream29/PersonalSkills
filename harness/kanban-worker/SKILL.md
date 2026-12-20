---
name: kanban-worker
description: Use when explicitly asked to execute or watch an authorized kanban Executable queue, including task recovery, dependency-aware parallel dispatch, delegation and resource coordination.
---

# Kanban Worker

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../ask-user/SKILL.md")

/** Explicit worker assignment only. Frontier and running work are views, not new task records. */
suspend fun consumeExecutableQueue(board: Path, watch: Boolean = false) {
    // Confirm once via ask-user: scope including arrivals, limits and delegation (no default agent).
    val policy = `Resolve dispatch policy`(board, watch)
    while (true) {
        `Apply user changes to admission, watch and execution independently`(policy)
        // On entry and after each wake, recover owned or handed-off Active cards under their flocks.
        // Match agents and terminals to script positions before retrying any uncertain operation.
        val state = `Reconcile cards, actual results, running operations and available resources`(board)

        // F(A): steps enabled by each owned script's /*PC*/, dependencies and verified outputs.
        // A child result enables parent review, not automatic Done. Block only dependent steps.
        val frontier = `Find enabled steps of runActiveTask`(state.owned)
        // Admission proposes claims only. Exclude templates, resource-only cards and assigned children.
        val claims = if (policy.acceptsNewTasks)
            `Propose authorized queue claims`(state.queue.filter { it.isReady() }, policy)
        else emptySet()

        // Greedily maximize safe parallelism (decompose orthogonal slices when helpful), respecting priority and avoiding starvation.
        // Check writes and resources against running AND selected work; do not serialize whole cards over light write
        // overlap or heavy build contention—edit in ephemeral per-task worktrees (skip heavy builds there),
        // then integrate into the primary checkout for consolidated serial verification.
        // Count cards and children together; a waiting parent keeps its card lock but no execution slot or child resources.
        val candidates = (frontier + claims) - state.running
        val batch = `Select compatible work`(candidates, state.running, state.resources, policy)
        if (batch.isNotEmpty()) {
            // Claim through claimExecutableTask under the stable flock; retain the lock through runActiveTask.
            // Delegate only through the parent script to a user-chosen agent, within scope.
            // Child cards specify deliverables, dependencies, writes and resources and own their locks.
            `Start and track without a batch barrier; release step resources on every exit`(batch)
            // Recheck stale claims. Defer contention until the relevant lock or state changes.
            continue
        }
        if (state.running.isEmpty()) {
            `Report changed outcomes and blockers`(state)
            if (!policy.watch) return
        }
        `Subscribe, recheck, then await instructions, progress, board or resource changes`(board, state)
    }
}
```
