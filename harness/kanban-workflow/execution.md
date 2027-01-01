# Kanban Execution

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

actual suspend fun runExecutableTask(task: Task) =
    executeGoals(`Only this explicitly assigned card and its authorized subtasks; no arrivals`(task))

actual fun Task.isReady(): Boolean = phase == Phase.Executable && dependencies.all { it.phase == Phase.Done }

// Each independent Scope outcome counts once, from authorization and entry (not claim) to delivery.
// Minimize sum w * (delivery - entry); user priorities set w, equal by default.
// Splitting cards, launching agents and collecting receipts do not reduce the backlog.
internal suspend fun executeGoals(mandate: Mandate) {
    // Execute the delegation and settled plan, including any explicitly authorized checks; reuse sourced decisions
    // without re-asking or designing. Prior "planner stops at enqueue" notes do not block mandated runs;
    // honor real pauses, limits and project grouping.
    `Arm requested intake before scanning; rearm on wake. Release only owned subscriptions on exit`(mandate).use { events ->
        while (true) {
            val facts = `Reconcile all in-scope work on entry or recovery, then changes. Apply stops and holds.
                Match saved calls to agents, terminals and results. Unknown effects stay in flight; retry only
                proven non-starts. Reuse evidence across goals until its premises change. Derive remaining
                operations from the selected script path, settled decisions, dependencies and outstanding
                effects, including assigned recovery, handoffs and closure. Before executionUnits, block
                claiming an Executable card with unsettled design or verification premises or a legacy
                unresolved gap and return it to planning by filename, version and receipt; in Active, pause
                only affected steps, keep calls and outputs, and record the gap for the planning owner without
                moving, replanning or re-asking (approved contract changes and runtime waits are not gaps).
                Anchor each blocker to its exact step and unblocker state (active vs failed/archived/unowned);
                no-resend/no-self-decision never means waiting indefinitely on a dead predecessor—escalate it
                through the original handoff for recovery without resending or deciding on its behalf`(mandate)
            // allows checks scope, current grants and holds per operation. Capacity counts live work,
            // not Active cards. A receipt enables settlement, not another launch.
            val enabled = facts.operations.filter { op ->
                (if (op.claim) op.task.isReady() else op.task.phase == Phase.Active && op.owned) &&
                    mandate.allows(op)
            }.flatMap { op ->
                // Keep coordination, receipt handling and any assigned acceptance with their owners.
                // Split only settled work; never call executionUnits to reopen design.
                if (!op.isExecution) listOf(op)
                else `Expand settled frontier work into units (including repairs and resumes) without
                    assuming separate merge, compile or acceptance phases; preserve each unit's inputs,
                    dependencies, grants and call identity`(op, executionUnits(op.work))
            }.filter { it.preconditionsHold && mandate.allows(it) && !it.inFlight }.mapNotNull { op ->
                if (!op.isExecution) op
                else `Bind executionRunner to this unit; record an unavailable runner as a blocker,
                    not local work`(op, ::executionRunner)
            }.mapNotNull { op ->
                // Runner (who) and device (where) are orthogonal; no headroom blocks instead of overloading.
                `Bind device via devices.selectDevice when present`(op)
            }.filter { it.resourcesAvailable }
            val batch = `Select mutually compatible steps without starvation. Compare delivery time saved
                across goals against context, handoff, integration and rework costs. Prefer finishing and
                closing owned Active cards over claiming new Executable work; cap concurrent Active WIP
                to prevent cross-card write collisions and context bloat. No fixed ordering.
                Use isolated branches or worktrees for multi-step refactors and parallel edits until closed (never pollute the releasable mainline working tree or use worktrees for unrequested acceptance); serialize conflicting writes and heavy builds per host and resource.
                Reserve idle capacity only for a specific competing step with a wake`(enabled, facts)
            val (launches, local) = batch.partition { it.background }
            var progressed = false
            try {
                for (op in launches + local) {
                    if (`Selection invalidated by new input or a completion`(facts)) break
                    if (!advance(op)) {
                        events.`Note the unmet condition, including lock contention`(op)
                        continue
                    }
                    progressed = true
                    if (!op.background) break // One local checkpoint, after independent launches.
                }
            } finally {
                val saved = `Collect this owner's unsynced milestones, blocks and handoffs, including Done and interrupted moves`(mandate)
                syncBoardChanges(*saved)
            }
            if (progressed) continue
            // Contention, repeated status/mtime checks and watcher ticks are neither progress nor delivery.
            // With backlog and zero in-flight work or held locks, re-split remaining cards for independent
            // settled steps (preserving real approval and scope limits, e.g. design-only enqueue) before waiting.
            // Arm before rechecking, including on an empty first scan.
            val wakes = events.`Cover live calls, inputs, dependencies, resource releases, reservations and open intake.
                Require each waited blocker to name an active event-producing owner or explicit escalation exit.
                Use bounded rechecks for contention without release events. Drop obsolete subscriptions`(facts)
            if (`Inputs changed or an unreserved step or unit can run now; recheck actual locks and capacity`(facts, wakes)) continue
            `Record changed deliveries and blockers (including any with no wake source) in the existing handoff for the parent to pull`(facts)
            if (wakes.isEmpty()) return
            `Await any relevant change`(wakes)
        }
    }
}

// One owner until delivery or explicit transfer; the executor can differ. Same short flock by board
// and stable filename across phases and worktrees. No external work, waits or Git under it.
// For a shared batch build/check, record reservations, failures and retries once in the batch
// handoff (not per card); only final card settlement writes back per card under flock.
// On unchanged-input or narrow-fix retries, reuse the prior baseline and verify only delta paths
// (skip re-hashing unchanged files or piping docs to /dev/null). Retry failed targets directly on
// the slot-holding executor when no design or broad edit intervenes, avoiding bookkeeping relays.
private fun advance(op: Operation): Boolean {
    val task = op.task
    val intent = task.tryWithFlock {
        `Reload the unique card; reject drift in owner, revision, grants, dependencies or pending work.
            Claim only if still ready, saving Active and owner together; never reopen Done.
            Reserve this call once in Task State by script position and invocation, or return null`(op)
    } ?: return false
    val receipt = `Acquire resources without waiting; on conflict record not started. Recheck owner, revision
        and grant. For execution, use the selected runner locally only on a match; otherwise dispatch the
        assigned unit through the parent script. Keep the call ID, result or uncertainty in the caller's
        handoff even on failure. Release resources when actual use ends`(intent)
    return task.withFlock {
        val current = `Reload the unique Active card matching owner and reserved call; otherwise return null
            without writing`(intent) ?: return@withFlock false
        val valid = `Check revision, prerequisites and grants against the saved reservation`(current, intent)
        // What happened is a fact even when it no longer satisfies the plan.
        // Keep Task State concise: retain current state, blockers, recovery anchors and final deliverables;
        // replace superseded bookkeeping instead of appending verbose play-by-play logs or full-tree SHA-256 dumps.
        `Record the original call's result or unresolved state in Task State: clear proven non-starts,
            save pending or unknown calls and their wake, or record definite success or failure and actual
            effects against their original version`(current, receipt)
        if (!valid) return@withFlock false
        `Advance only when the step's condition holds or its planned failure branch applies`(current, receipt)
        // Only calls on the selected script path are children of this run, not every import.
        val children = `Resolve required subtask calls from the selected path`(current)
        // Code tasks reach Done only after changes pass one fresh-context read-only Astra diff review (unless explicitly skipped), are merged into the target branch/tree, and satisfy agreed checks—never for stranded patches or isolated outputs.
        if (current.script.finished && children.all { it.phase == Phase.Done } &&
            `Deliverables, agreed acceptance and pre-Done handoffs are satisfied; no effects remain unresolved`(current)) {
            current.moveTo(Phase.Done)
            return@withFlock true
        }
        receipt.started || receipt.advanced
    }
}
```
