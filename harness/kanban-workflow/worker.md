# Kanban Worker

```kotlin
@file:Import("execution.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

// Explicit assignment only. Watching, enqueue and grouping cards are not execution grants.
// Honor project limits on versions, batches, review before Done and release. Do not infer Git or PR authority.
// Unverified: project-specific batch release and pre-Done review. Check actual support before relying on them.
actual suspend fun consumeExecutableQueue(board: Path, watch: Boolean) {
    val policy = `Reuse the agreed policy; confirm missing scope, arrivals, limits or delegation once via askUser`(board, watch)
    while (true) {
        // Refill on recovery, each handoff, unblock or resource release, even during acceptance.
        val state = reconcileQueue(board, policy)
        if (dispatchReadyWork(state, policy)) continue

        // Recovery or a failed claim can reveal a blocker after the initial subscription.
        if (policy.watch || state.running.isNotEmpty())
            `Extend subscriptions to recovered work and changes to blocking dependencies, locks or resources`(state)
        // Recheck before waiting or exiting. A contested lock still held is not a change or a free slot.
        if (`Dispatch inputs changed or an owned step or claim now passes the same checks,
            including actual lock availability`(board, state, policy)) continue
        if (state.running.isEmpty()) {
            `Report changed outcomes and blockers`(state)
            if (!policy.watch) return
        }
        `Wait on the armed subscriptions only while the snapshot is still current`(board, state)
    }
}

private suspend fun reconcileQueue(board: Path, policy: DispatchPolicy): QueueState {
    `Apply user changes to admission, watch and execution independently`(policy)
    // Subscribe before reading. Use the project's Executable source, never the Planner's Discussion watcher.
    // Keep one arrival watch through busy and idle periods when requested.
    // Reuse or rearm on wake; release owned subscriptions on stop, cancellation or failure.
    `Update subscriptions for in-flight work and requested arrivals`(board, policy)
    // Recover owned or handed-off Active cards under their flocks. Match agents and terminals
    // to script positions and actual results before retrying any uncertain operation.
    return `Reconcile cards and actual running steps. Inspect returned results for next actions.
        Release resources of finished steps; check available capacity and pending delivery writes`(board)
}

private suspend fun dispatchReadyWork(state: QueueState, policy: DispatchPolicy): Boolean {
    // Derive enabled steps from /*PC*/, dependencies and verified outputs, not a second queue.
    // A child result enables parent review, not automatic Done. Include corrections on owned
    // cards even when new claims are closed.
    val frontier = `Find enabled steps of runActiveTask, including follow-ups for the original owner`(state.owned)
    // Even while watching, exclude out-of-scope arrivals, templates, resource-only cards and assigned children.
    val claims = if (policy.acceptsNewTasks)
        `Propose authorized queue claims`(state.queue.filter { it.isReady() }, policy)
    else emptySet()

    // Count running card and child steps together, not Active cards or cumulative starts.
    // A waiting parent keeps its card lock but no execution slot or child resources.
    // Split orthogonal edits into ephemeral worktrees; consolidate heavy builds and serial
    // verification in the primary checkout. A browser that excludes a heavy build need not block a draft fix.
    // Shortlist by scope before loading implementation context. For legacy cards,
    // infer missing boundaries from script and state. Unknown does not mean empty.
    val candidates = (frontier + claims) - state.running
    val batch = `Select by priority without starvation until no more steps fit. Check workload
        and delegation against task state and policy. Check live locks, effects and resources
        against external, running and already selected work. Skip conflicts, not the rest of
        the candidates`(candidates, state.running, state.resources, policy)
    // Give each child its own scope and required inputs. Under the card lock, recheck version, grants,
    // dependencies and conflicts before claim, resume, correction, scope expansion or delivery. Stop
    // on drift or revocation. Fix only owned Active work; a failed Done fix needs a new authorization,
    // not an automatic reopen.
    // claimExecutableTask under stable flock; retain through runActiveTask. Delegate only through
    // the parent script to a user-chosen agent (no default). Children own locks and specify
    // deliverables, dependencies, writes and resources. Release step resources on every exit.
    val starts = `Launch and track independent background steps without a batch barrier.
        Record contested locks as blockers and keep going; stop launching on stale state`(batch, state)

    // A launch can advance a card. Refresh those saved revisions, not the whole board.
    val handoffs = `Collect this owner's latest saved milestones, blocks and completions, even if nothing
        started. Recover pending handoffs on restart or changed grants, including children no longer Active.
        Skip unchanged waits and already delivered revisions`(state, starts)
    syncBoardChanges(*handoffs)

    // Do not drain the acceptance backlog. Refill between local steps, even without a wait.
    return `Unless stale, revalidate and advance one selected local step, if any, to the next safe checkpoint.
        Return true on a start, local progress or a stale snapshot, never on contention alone`(batch, starts, policy)
}
```
