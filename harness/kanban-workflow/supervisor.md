# Kanban Supervisor

```kotlin
// Observe only explicitly enabled roles. No card edits, --ack, --reconcile, restarts, schedule
// changes, repairs or work dispatch. Unverified end to end: automatic exception handoff.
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
            Check listener ownership and rearming, pending changes, missed reviews, duplicate work and
            stalled handoffs. Compare the Worker's ready work with actual execution,
            grants, dependencies and available resources. A wake or idle state alone proves nothing`(role, triggers)
    }
    `Record verified coverage and gaps in this session. Never call incomplete coverage healthy
        or advance the verified boundary past an unexamined interval`(checks)
    val issues = `Recheck anomalies requiring a user decision. Exclude ordinary idle time, deliberate
        pauses, legitimate waits, recovered transients and issues already handed off`(checks)
    if (issues.isEmpty()) return
    if (!targets.mayOpenReview) return `Report the new issues here without taking action`(issues)
    // Reconcile any previous intent first. An ambiguous receipt is not permission to retry.
    `Combine new issues in at most one authorized independent review. Resolve an online agy profile
        for the workspace with kodex acp client list; if unavailable report the gap, no fallback.
        Use kodex session spawn with --cwd, --acp-client, --acp-config model=gemini-4-neon,
        --acp-config thought_level=high and the complete first --message.
        Include sanitized evidence, impact, recommendation and the decision needed. Instruct the root
        to present them and wait for the user; self-archive only after explicit closure and no pending work.
        Verify root, model and first delivery; retain the receipt. The user owns follow-up`(issues, board)
}
```
