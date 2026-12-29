# Kanban Review

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("cards.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

// Neon hosts the fixed dialogue by default. Present settled options,
// relay feedback and apply receipts. No investigation, technical approval or design dispatch on arrival.
// Keep existing bindings, including older in-flight reviews.
actual suspend fun reviewIssue(issue: Task) {
    while (true) try {
        // Filter by commit_type (IndexEvent.Steer for inputs; AssistantMessage.Final for cited receipts)
        // or targeted kodex agent sql; never dump unfiltered commit groups or swallow query errors.
        // In a batch, capture each query’s raw structured output separately. Check exit status and response
        // errors before summarizing; never split mixed terminal displays by marker or line number.
        // Locate via metadata; read full text whenever comparing content, hashes or writing back.
        // A designer's cross-tree message is a design result, even when
        // represented as UserMessage. It is never a human grant or approval.
        val events = `Batch checks for this root and card only: first delivery, owner, designer, ask and move
            receipts. Read ordered IndexEvent.Steer inputs (UserMessage, AskUserAnswered, user_note and
            unconsumed recorded inputs) and exact cited receipts by agent, commit/part index, author and version;
            fetch full original inputs on first binding or recovery, and only new inputs or unsettled receipts thereafter`(issue)
        // Wait for the scheduler's short flock. In a Git checkout use .git/kanban-locks/<filename without .md>.lock
        // for exclusion only. Never write state into the lock, replace it or search other cards for a template.
        val current = issue.withFlock {
            `Locate the stable filename in the five phases. Require a unique card and my binding across revisions.
                On first claim require the exact handoff and unique first receipt.
                Save the root ID, handoff version and solver receipt; bind the plan
                to the resulting metadata-only revision. Stop on conflict.
                Preserve edits; associate each input once with its original question
                and revision. Later objections suspend approval; a superseded question cannot authorize a new draft.
                Keep refusals and holds until explicitly superseded:
                distinguish pausing the review from confirming a route but withholding enqueue.
                Recover each unfinished move by receipt, not by whether an answer was saved`(issue, events)
        }
        if (current.confirmedEnqueue || current.explicitFinalClosure) return archiveOwnReview(issue)
        if (current.reviewDeclinedOrDeferred || current.moveUncertain || current.phase !in setOf(Phase.Discussion, Phase.Planning))
            return syncBoardChanges(issue)
        // A design may predate this workflow or be a user revision. Never fall back to the opening question.
        val step = when {
            current.hasMatchingDesignResult -> {
                // A designer's cross-tree message is a design result, even when
                // represented as UserMessage. It is never a human grant or approval.
                issue.applyPlan(`Consume the original designer's settled result or gap for the latest inputs`(current))
            }
            current.hasUnsentUserRevision -> {
                `Recover by input IDs and original receipts. Forward only missing
                    feedback, snapshot, grants and choices requiring a different design
                    to the recorded Astra designer for planRevision on the revised scope.
                    Reuse original seats for affected claims. Collect child results by
                    normal completion; a bound designer in another tree returns one
                    result to this independent root. Never replace a missing receipt
                    with another designer`(current)
                return
            }
            current.designOutstanding ->
                return `Resume collection by assignment receipt. If delivery failed, recover only the
                    missing result from the same designer; do not restart review or ask from stale text`(current)
            current.hasNewAnswer || current.hasUnfinishedMove ->
                issue.applyPlan(`Match the exact prepared option, reply and grant for this version. Notes
                    and ambiguity are not approval; distinguish explicit user enqueue from project direct
                    entry, and preserve route-only and hold/deferral outcomes. Neither route confirmation
                    nor plain enqueue covers unapproved special contract changes`(current))
            current.unchangedPendingQuestion || current.pausedAfterPlanning -> return
            else -> `Load only the remaining decision from the current complete settled version and
                applied receipts. After route confirmation only missing approval can remain`(current)
        }
        if (step.enqueued) return archiveOwnReview(issue)
        syncBoardChanges(issue)
        if (step.technicalGap != null)
            return `Outside lock, continue step.technicalGap with the original planning owner`(issue, step)
        if (step.blocked || !step.complete || step.questions.isEmpty()) return
        if (!issue.askPlanDecision(step.questions)) return // Resume on reply; no second wait or duplicate question.
        // An immediate answer takes the same recovery path as a later message.
    } catch (_: ReviewOutdated) {
        `Invalidate stale actions. Keep the binding; report changed premises to the original planning owner
            for revalidation, never transfer approval or ask the user to repair a technical gap`(issue)
        return
    }
}

internal suspend fun Task.askPlanDecision(questions: List<Question>): Boolean {
    this.withCurrentDraft { `Require this version still lacks the named decision or authority before presenting`(this, questions) }
    // Create durably (no `--wait` in Kodex CLI) so the ask and ask_id survive disconnects.
    // Associate the durable ask and its answer with this root, its original question, the revision and the original card.
    // Parse all Kodex CLI ask receipts per `ask-user/SKILL.md` (single source of truth).
    // On a lost receipt or CLI disconnect, check `kodex ask get <ASK-ID>` or `kodex ask list --agent <own root>`
    // and Steer answers first.
    val ask = `Recover by purpose, this root, ask ID, card, revision, original choices and Steer inputs.
        Reuse a matching pending question for a route, special approval or enqueue only for the same card,
        revision, choices and consequences; consume an existing answer; stop if an ask outcome stays unknown.
        Re-ask once durably for the same unchanged settled version only when an identified ask is confirmed
        withdrawn (legacy ask get or native ask wait returning exact ASK_UNAVAILABLE, or new ask get exiting 1
        with a valid ok:false envelope where error.code == "ask_unavailable" and outcome == "rejected") AND a
        successful complete self-list (kodex ask list --agent <own root>) confirms absence with no Steer answer,
        noting the old ID; never re-ask on lookup failure or an empty list alone. Never transfer approval to a
        changed plan. If replacing an obsolete ask, withdraw it where supported or identify its ID as obsolete
        in the replacement. Never answer for the user. Only for a missing decision, show Astra's recommendation,
        ask once and retain the ID and revision`(this, questions) {
        askUser(questions)
    }
    return ask.answered
}

// Uses cards.md enqueueSettled as the sole Executable move path. Before handoff only the mandated Planner writes; after handoff only the bound root writes.
// A design receipt is not enqueue authority.
internal fun Task.applyPlan(revision: Proposal) = withCurrentDraft {
    val step = `Require the mandated unbound Planner with no reserved handoff or the bound dialogue root.
        Check ownership, revision, author, inputs and authority.
        Save changed text, designer ID and applicable receipts.
        Consume each input once and retain unfinished effects`(this, revision)
    if (step.blocked || !step.complete || step.noAction) return@withCurrentDraft step.withoutAction()
    `Require the original designer's exact result and either its fast-path
        receipt or both settled review receipts. Never reclassify here`(this, step)
    if (step.routeConfirmed) {
        `Enter or resume Planning unchanged under the recorded route grant. Preserve separate holds`(this, step)
        if (step.enqueueOnHold) return@withCurrentDraft step.withoutAction()
        if (step.hasEnqueueAuthority) {
            `Save with this revision the same-version enqueue basis, special decisions, sources and preserved limits; never frame Planner stopping here as a ban`(this, step)
            val gap = enqueueSettled(step.version)
                ?: return@withCurrentDraft `Complete any unfinished reference repairs and record their receipt, or consume the existing receipt without repeating repairs; return enqueued receipt`(this, step)
            return@withCurrentDraft `Classify gap without external calls: held or declined returns
                withoutAction; technical gaps are recorded and returned as step.technicalGap for the
                original planning owner outside lock; uncovered user decisions keep the planning
                question/resume path, asking only for missing special approval when enqueue is already granted`(this, step, gap)
        }
    }
    `Return only the outstanding user decision: route, required special approval or enqueue approval,
        distinguishing explicit user enqueue from project direct entry, route-only and hold/deferral.
        Save the current question and actions against the resulting version`(this, step)
}

// No child calls, waits, investigation or Git under lock. Only mechanically equivalent link moves preserve receipts.
internal fun <T> Task.withCurrentDraft(action: () -> T): T = withFlock {
    `Reload the unique card by board and stable filename; stop on conflicting binding, ownership or stage`(this)
    if (`New input, changed premises or a different grant`(this)) throw ReviewOutdated()
    if (`Only phase links changed; identical targets and remaining content`(this))
        `Rebind receipts to the equivalent revision`(this)
    else if (`Draft differs from expected`(this)) throw ReviewOutdated()
    `Run action and track resulting revision`(action)
}

// A stopped turn, pending question, revision, evidence wait or failed move is not a finished review.
private fun archiveOwnReview(issue: Task) {
    `Verify I am the dedicated bound review root, not the scheduler; no outstanding work or unanswered decision`(issue)
    `Require recorded final closure or confirmed authorized enqueue (including Active or Done); consume the completed reference repair receipt (finish missing repair or cleanup only on recovery) and release locks`(issue)
    syncBoardChanges(issue) // Leave any later Worker move to its owner.
    // Archive the Session, never delete it or advance the card further. On recovery retry only missing cleanup.
    sh("kodex session archive --agent \"\$KODEX_AGENT_ID\"")
    `Verify session archive receipt has result.root_agent_id matching this root and result.lifecycle object with type == "archived" (per ask-user/SKILL.md; legacy null opposite-branch tolerance applies only to legacy receipts); if the receipt is missing or outcome is unknown, query the same root via kodex agent status first (check result.agent_id matching this root — no root_agent_id — result.session_type == "Root.Archived", and result.lifecycle.type == "archived") and never replay session archive; report unresolved failure`()
}
```
