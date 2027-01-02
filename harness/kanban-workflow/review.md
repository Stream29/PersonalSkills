# Kanban Review

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("cards.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

// Fixed dialogue (default Neon). Present settled options, relay feedback and apply receipts.
// No investigation, technical approval or new design on arrival. Preserve older bindings.
actual suspend fun reviewIssue(issue: Task) {
    while (true) try {
        // Batch by commit_type or targeted kodex agent sql. Check each exit and error separately;
        // don't dump groups or split mixed displays. Locate by metadata; compare/hash/write full text.
        val events = `This root and card: read ordered IndexEvent.Steer (UserMessage, AskUserAnswered,
            user_note), outstanding inputs and cited AssistantMessage.Final receipts by author,
            agent, commit/part and version. On bind/recovery include originals, first delivery,
            owner, designer, asks and moves; then only new or unsettled items`(issue)
        // Share scheduler flock: .git/kanban-locks/<filename without .md>.lock. Exclusion only;
        // never replace it, store state there or borrow a template from another card.
        val current = issue.withFlock {
            `Require unique card across five phases and my binding. On claim match handoff and
                unique first delivery; save root, version and solver receipt, rebind plan to
                metadata-only revision. Stop on conflict. Preserve edits. Bind inputs once to
                original question and revision. Objections suspend grants. Keep refusals and holds
                until superseded; holding enqueue isn't pausing review. Recover moves by receipt,
                not a saved answer`(issue, events)
        }
        if (current.confirmedEnqueue || current.explicitFinalClosure) return archiveOwnReview(issue)
        if (current.reviewDeclinedOrDeferred || current.moveUncertain ||
            current.phase !in setOf(Phase.Discussion, Phase.Planning)) return syncBoardChanges(issue)

        // A designer's UserMessage is a result, never human authorization.
        val step = when {
            current.hasMatchingDesignResult ->
                issue.applyPlan(`Original designer's result or gap for latest inputs`(current))
            current.hasUnsentUserRevision ->
                return `By input IDs and receipts send only missing feedback, snapshot, grants and
                    choices to original Astra designer for planRevision. Reuse both original seats
                    on affected claims. Await child results or one cross-tree reply here`(current)
            current.designOutstanding ->
                return `Resume by receipt. Recover only missing result from same designer; no restart`(current)
            current.hasNewAnswer || current.hasUnfinishedMove ->
                issue.applyPlan(`Match exact option, reply and grant. Notes or ambiguity aren't approval`(current))
            current.unchangedPendingQuestion || current.pausedAfterPlanning -> return
            else -> `Load remaining decision from current settled plan, never the opening question`(current)
        }
        if (step.enqueued) return archiveOwnReview(issue)
        syncBoardChanges(issue)
        if (step.technicalGap != null) return `Return gap to original planner outside lock`(issue, step)
        if (step.blocked || !step.complete || step.questions.isEmpty()) return
        if (!issue.askPlanDecision(step.questions)) return // resume here; immediate answers loop
    } catch (_: ReviewOutdated) {
        return `Invalidate stale actions, keep binding and return drift to planner, not user`(issue)
    }
}

internal suspend fun Task.askPlanDecision(questions: List<Question>): Boolean {
    withCurrentDraft { `Require decision still missing on this version`(this, questions) }
    // Durable Kodex asks only (no --wait). Parse and recover per ask-user; also check Steer.
    // Re-ask once on unchanged version only with BOTH:
    // 1. Exact ASK_UNAVAILABLE from legacy get or native wait, or get exit 1 with valid
    //    ok:false, error.code="ask_unavailable" and error.outcome="rejected".
    // 2. Successful complete kodex ask list --agent <own root> shows absence AND no Steer answer exists.
    // Record the withdrawn ID. An empty list or lookup error alone never warrants re-asking.
    val ask = `Match root, card, purpose, revision, choices, consequences and ask ID.
        Consume answer or reuse pending; stop on uncertainty. Withdraw obsolete asks or cite
        replaced ID. Never transfer approval or answer for user. Show Astra's recommendation
        before asking once; retain ID and revision`(this, questions) { askUser(questions) }
    return ask.answered
}

internal fun Task.applyPlan(revision: Proposal) = withCurrentDraft {
    val step = `Require authorized Planner without reservation/binding, or bound root only.
        Check author, inputs and grant. Save revisions, designer ID and receipts; consume each
        input once and retain unfinished effects`(this, revision)
    if (step.blocked || !step.complete || step.noAction) return@withCurrentDraft step.withoutAction()
    `Require designer's exact result and fast-path or both settled review receipts; never reclassify`(this, step)
    if (step.routeConfirmed) {
        `Enter or resume Planning under original route grant; preserve holds`(this, step)
        if (step.enqueueOnHold) return@withCurrentDraft step.withoutAction()
        if (step.hasEnqueueAuthority) {
            `Save enqueue basis, special decisions, sources and limits for this version`(this, step)
            val gap = enqueueSettled(step.version) // sole Executable move
                ?: return@withCurrentDraft `Finish only missing link repairs; return move and repair receipts`(this, step)
            return@withCurrentDraft `Classify locally: hold/refusal → withoutAction; technical →
                record technicalGap for planner; human → ask only missing decision`(this, step, gap)
        }
    }
    `Save remaining question and actions on resulting revision. Distinguish route only, user
        enqueue, project direct entry and hold/deferral. Neither route nor plain enqueue grants
        special changes`(this, step)
}

// No external work, waits or Git under flock.
internal fun <T> Task.withCurrentDraft(action: () -> T): T = withFlock {
    `Reload by board and stable filename. Stop on duplicate or conflicting binding, owner or phase`(this)
    if (`New inputs, changed premises or grant`(this)) throw ReviewOutdated()
    if (`Only phase links changed with identical targets and remaining text`(this))
        `Rebind receipts to equivalent revision`(this)
    else if (`Unexpected draft`(this)) throw ReviewOutdated()
    `Run and track resulting revision`(action)
}

private fun archiveOwnReview(issue: Task) {
    `Require dedicated bound root, no pending work or decision, and explicit final closure
        or confirmed authorized enqueue (even if now Active/Done). Finish only missing link
        repairs or cleanup, consume receipts and release locks`(issue)
    syncBoardChanges(issue)
    sh("kodex session archive --agent \"\$KODEX_AGENT_ID\"") // never delete or move further
    `Require result.root_agent_id matching this root and result.lifecycle.type=archived.
        If uncertain check kodex agent status: matching result.agent_id, session_type=Root.Archived
        and lifecycle.type=archived. Never replay archive; report unresolved failure`()
}
```
