# Kanban Execution

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

actual suspend fun runExecutableTask(task: Task) =
    executeGoals(`Only this explicitly assigned card and its authorized subtasks; no arrivals`(task))

actual fun Task.isReady(): Boolean = phase == Phase.Executable && dependencies.all { it.phase == Phase.Done }

// Minimize priority-weighted time from authorized entry to delivery per independent outcome.
// Equal weights unless the user prioritizes. Splits, claims and launch receipts don't count.
internal suspend fun executeGoals(mandate: Mandate) {
    // Follow settled decisions and assigned checks without re-asking. Planner stopping at enqueue
    // isn't a hold. Respect actual pauses, limits and project grouping.
    `Arm requested intake before scan; rearm on wake; release only our subscriptions`(mandate).use { events ->
        while (true) {
            val facts = `Reconcile all on entry/recovery, then changes. Match agents, terminals and
                results to saved calls. Unknown effects remain in flight; retry proven non-starts only.
                Reuse valid evidence. Derive remaining work from the selected path, dependencies
                and effects, including recovery, handoff and closure`(mandate)
            // Before splitting, return unsettled design, verification or legacy gaps to Planning by
            // filename/version/receipt. Don't claim Executable. For Active log the gap, keep calls and
            // outputs and pause affected steps only; don't move or redesign. Approved changes and
            // runtime waits aren't gaps. Name blocked step and unblocker status. Escalate failed,
            // archived or unowned predecessors via original handoff; never resend or decide for them.
            val enabled = facts.operations.filter {
                mandate.allows(it) && (if (it.claim) it.task.isReady() else it.owned && it.task.phase == Phase.Active)
            }.flatMap {
                // Keep coordination, receipts and acceptance with their owners. Split settled
                // execution only, including repairs and resumes. Don't invent separate phases.
                if (it.isExecution) `Expand preserving inputs and call identity`(it, executionUnits(it.work))
                else listOf(it)
            }.filter { mandate.allows(it) && it.preconditionsHold && !it.inFlight }
            val batch = `Bind executionRunner per execution unit; select device independently via
                devices.selectDevice when present. Missing runner, resources or headroom block.
                Count live work, not cards. Balance delivery against context, coordination and rework.
                Prefer closing owned Active over new claims without starvation. Bound Active WIP.
                Isolate parallel edits and multi-step refactors on branches/worktrees until closed;
                no unrequested acceptance. Serialize conflicting writes and heavy builds per host
                and resource. Reserve idle capacity only for a specific competitor with a wake`(
                enabled, facts, ::executionRunner)
            val (launches, local) = batch.partition { it.background }
            var progressed = false
            try {
                for (op in launches + local) {
                    if (`Selection invalidated by input or completion`(facts)) break
                    if (!advance(op)) {
                        events.`Note unmet condition (incl. contention)`(op)
                        continue
                    }
                    progressed = true
                    if (!op.background) break // One local step after independent launches.
                }
            } finally {
                val saved = `Collect owner's unsynced milestones, blocks and handoffs
                    (incl. Done and interrupted moves)`(mandate)
                syncBoardChanges(*saved)
            }
            if (progressed) continue
            // Polls, mtime, watcher ticks and contention aren't progress. With backlog but no
            // live work or locks, re-split for independent steps within existing grants.
            val wakes = events.`Arm calls, inputs, dependencies, releases, reservations and intake;
                drop obsolete watches. Require an active event source or escalation per blocker.
                Bound rechecks for contention without release events`(facts)
            if (`After arming, inputs changed or work can run given locks, capacity and reservations`(facts, wakes))
                continue
            `Record changed deliveries and blockers, even without wakes, in parent handoff`(facts)
            if (wakes.isEmpty()) return
            `Await any relevant change`(wakes)
        }
    }
}

// One owner until delivery or explicit transfer. Short flock by board and stable filename
// across phases/worktrees; no external work, waits or Git inside. For shared builds/checks
// reserve and log failures/retries once per batch; lock each card at settlement.
// On unchanged inputs or narrow repairs reuse baseline and check only changed paths.
// Retry failed targets on the slot holder unless design or broader edits intervened.
private fun advance(op: Operation): Boolean {
    val task = op.task
    val intent = task.tryWithFlock {
        `Reload unique card. Reject owner, version, grant, dependency or pending-work drift.
            Claim only if ready; save Active and owner together. Never reopen Done.
            Reserve once in Task State by script position and invocation, else return null`(op)
    } ?: return false
    val receipt = `Acquire without waiting; conflict means not started. Recheck owner, revision and grant.
        For execution run locally only on runner match, else dispatch via parent. Retain call ID and
        result or uncertainty in handoff even on failure. Release resources at end of use`(intent)
    return task.withFlock {
        val current = `Require unique Active card matching owner and reserved call, else null`(intent)
            ?: return@withFlock false
        val valid = `Check revision, prerequisites and grants against reservation`(current, intent)
        // Outcomes are facts even on drift. Concise Task State: state, blockers, recovery anchors,
        // deliverables; replace superseded bookkeeping (no verbose logs or full-tree SHA-256 dumps).
        `Record result: clear proven non-starts, save pending/unknown + wake, or log definite
            success/failure and actual effects on original version`(current, receipt)
        if (!valid) return@withFlock false
        `Advance only on step condition or planned failure branch`(current, receipt)
        val children = `Resolve subtask calls on selected script path only (not all imports)`(current)
        // Code Done requires target-tree integration (not an isolated patch) and AGENTS.md's
        // default checks and fresh read-only Astra diff review unless explicitly exempted.
        if (current.script.finished && children.all { it.phase == Phase.Done } &&
            `Deliverables, agreed acceptance and pre-Done handoffs satisfied; no unresolved effects`(current)) {
            current.moveTo(Phase.Done)
            return@withFlock true
        }
        receipt.started || receipt.advanced
    }
}
```
