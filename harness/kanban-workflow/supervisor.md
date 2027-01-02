# Kanban Supervisor

```kotlin
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Multiple Supervisors may observe, diagnose and talk to the user in parallel; keep heavy execution
// out of this context so it stays responsive to user expectations.
// Default is read-only: no card edits, --ack, --reconcile, restarts, schedule changes, repairs or
// dispatch without an explicit user mandate.
// Unverified end to end: automatic exception handoff and user-mandated intervention boundaries.
actual fun supervisePipeline(board: Path) {
    val targets = `Read the project bindings, mandates, schedule IDs, expected cadence, time zones,
        watch mode, pauses, exceptions and escalation authority. Report unknown bindings`(board)
    val checks = targets.map { role ->
        val window = `From the last verified boundary through now. Start at the first expected trigger
            after activation. Include earlier unresolved gaps; account for pauses and rescheduling`(role)
        val triggers = `Compare intended and actual schedule owner, enabled state, cadence and next fire.
            For Kodex use kodex schedule list --all and kodex agent sql. Page agent_commits
            for IndexEvent.Steer.Schedule by agent_id, payload.schedule_id, time and stable commit/part
            keys. Include watcher or manual triggers
            when assigned; do not assume every role has a schedule`(role, window)
        `Trace expected triggers through receipt to completion, coalesced handling, progress or failure.
            Check listener ownership and rearming, pending changes, missed authorized reviews, duplicate work and
            stalled handoffs. Compare the Worker's ready work with actual execution,
            grants, dependencies, target artifacts and available resources.
            A wake, idle state or Done label alone proves nothing`(role, triggers)
    }
    `Record verified coverage and gaps in this session. Never call incomplete coverage healthy
        or advance the verified boundary past an unexamined interval`(checks)
    val issues = `Recheck anomalies requiring a user decision. Exclude ordinary idle time, deliberate
        pauses, legitimate waits, recovered transients and issues already handed off`(checks)
    if (issues.isEmpty()) return
    // Separate read-only oversight from user-mandated intervention (relay, rescue, reopen, takeover):
    // preserve the user's original grant verbatim when relaying (neither broaden nor narrow it),
    // reconcile the single active write owner and locks before any mutation, and return ongoing heavy
    // execution to a Worker or scoped executor once unblocked.
    // Active user-mandated supervision (unlike a single-pass scheduled check) is unfinished while
    // delegated subagents or tracked peer roots remain in flight: execute every relay/submit before
    // reporting, and stay suspended on `await_event` rather than ending the turn.
    if (!targets.mayOpenReview) return `Report the new issues here without taking action`(issues)
    // Reconcile any previous intent first. An ambiguous receipt is not permission to retry.
    val work = `Combine new issues into at most one authorized independent user review in the board workspace,
        with the complete unique first message: sanitized evidence, impact, recommendation and the decision needed.
        Instruct the root to present them and wait for the user; self-archive only after explicit closure and no pending work`(issues, board)
    val session = spawnSession(targetEnv = `Target environment for board workspace`(board), work = work)
    `Consume the returned Session and its receipts without repeating verification.
        On failure or uncertainty, preserve the original intent for recovery without recreating or resending.
        The user owns follow-up`(session)
}
```
