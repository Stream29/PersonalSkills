# Kanban Producer

```kotlin
@file:Import("issue-scan.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Unverified end to end: project change feeds with per-delivery snapshots. For a source audit
// without a feed use issue-scan.md directly. Load the board writer only for authorized edits.
actual suspend fun produceChanges(board: Path, watch: Boolean) {
    val source = `Resolve the project's existing change feed, card filter, out-of-repo history, grants and owners.
        Ignore templates, Draft, setup work and other owners' work outside the mandate`(board)
    // Before each dispatch, send or write, recheck the mandate. Use the same short history lock to
    // reserve an effect once and to save receipts or gaps. Never hold it over review, sends, waits or Git.
    fun checkRunning() = `On pause stop this pass, release only our listener and preserve pending work`(source)
    checkRunning()
    if (watch) {
        do {
            checkRunning()
            val listener = `Reuse or arm the project listener with exit notification. Match owner, environment,
                cwd, arguments and terminal. Resolve an unknown start before considering a replacement`(source)
            if (!listener.armed && !listener.exitedReady) `Report unavailable watch; reconcile once without polling`(source)
        } while (listener.exitedReady) // Offline changes can consume the watch immediately.
    }
    // First observation establishes a baseline. List backlog separately; no implicit historical review.
    // A digest signals change, not a snapshot. Recover every delivery from the owner's records,
    // even after coalesced edits or downtime. Missing records are gaps, not evidence of no deliveries.
    val pending = `Reconcile once, including unacknowledged changes and unfinished handoffs. Group by board
        and stable filename across all five phases. Resolve moves and duplicate paths. Recover by revision
        and receipts: exclude confirmed effects, hold unknown sends and resume only missing steps`(source)
    for (change in pending) {
        checkRunning()
        // Independent branches: a single save may change the plan AND record one or more deliveries.
        if (change.needsPlanHandoff) {
            `Route only the latest material revision and premises. Leave new unowned Discussion cards
                in the Planner inbox only if its project filter matches. Otherwise notify just the unique
                current owner, citing the original designer for that owner to reuse. Respect card holds.
                For missing, conflicting or archived owners report a gap and await explicit handoff.
                Never move the card or carry approval to a revised plan`(change)
        }
        // Review, reporting to the owner and filing independent findings can finish separately.
        for (delivery in change.unsettledDeliveries) {
            checkRunning()
            val result = `Reuse a matching review or an unchanged gap. Match board, card, delivery ID,
                snapshots, plan and premises`(delivery) ?: reviewTarget(source.repository, delivery, firstSeat = neon).also {
                `Save the result or gap and receipts before reporting`(delivery, it)
            }
            checkRunning()
            if (delivery.needsReport) `Confirm the original owner. Send only if known unsent; reconcile
                uncertain receipt without repeating the review or message. Only that owner records
                acceptance under the card lock. Missing evidence or receipt stays unresolved`(delivery, result)
            if (result.complete && delivery.hasPendingFindings && source.mayWriteDiscussion) source.history.withProducerLock {
                checkRunning()
                val cards = saveDiscussionEvidence(board, delivery, result)
                `Save confirmed edits and pending findings against this delivery`(cards, delivery)
            }
        }
        `Handle dependency and phase changes without treating progress, receipt writes, moves or equivalent
            link repairs as plan revisions. Save each outcome or recoverable gap before acknowledging
            the notification. Never acknowledge a batch until every member is accounted for`(change)
    }
    val edits = `Collect this Producer's confirmed Discussion revisions awaiting handoff, including interrupted ones`(source)
    if (edits.isNotEmpty()) syncBoardChanges(*edits)
}

// Use the project's command, filters and private state directory. For macOS kqueue adapters such as
// watch_cards.py, ARMED means subscribed; on one-shot READY exit re-enter produceChanges(watch=true)
// in the same session. The Planner's Discussion arrival watcher cannot recover edits across phases.
// Where supported: --reconcile once without replacing a listener, --pending to inspect, --ack ID only
// after durable accounting.
```
