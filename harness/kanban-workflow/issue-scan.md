# Issue Scan

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Named target: call reviewTarget directly. A scan selects one behavior or bounded invariant.
actual fun scanNextBehavior(repository: Path, board: Path, history: Path, structureReview: Boolean) {
    val lock = history.sibling(".${history.name}.issue-scan.lock")
    val written = lock.tryWithExclusiveDirectory(currentRun, reclaimOnlyIfOwnerFinished = true) {
        val notes = history.forRepository(repository) // external, absent = empty
        val pending = if (structureReview) emptyList() else
            `Recover only our reserved edits and handoffs by saved name and receipt`(notes, board)
        if (!`Human mandate covers repository, scope and cadence`()) return@tryWithExclusiveDirectory pending
        if (structureReview) {
            // Carry open reviews and decisions, not card quotas. Never drain prior writes.
            `Reconcile old card receipts read-only`(notes, board)
            if (`Interrupted session handoff`(notes)) {
                `Recover only that intent from creation and first delivery, including archived roots.
                    Update record and report session or gap. Silence proves nothing; never resend`(notes)
                return@tryWithExclusiveDirectory emptyList()
            }
        }
        val past = notes.`Apply corrections to prior evidence`(board.changedEvidence(notes.linkedCards))
        val focus = past.resumeUnblockedWork(board, neon) ?: run {
            val skip = past.pending + past.completed.`unchanged source, worktree and premises since baseline`(
                repository, board)
            `Pin one scope before review. A: regressions from board evidence, fixes and corroborated
                leads. B: large, high-churn or reopened changes. C: cross-module invariant such as
                isolation, cleanup, recovery or projection. Discount repeated local wins.
                Normally rotate A→B→C, rest a module after two consecutive rounds and maximize
                error impact or net maintenance saving. In structure mode maximize independent
                facts removed net of new machinery; rotation and cooldown only break ties`(
                repository, board, past, exclude = skip, structureReview = structureReview)
        } ?: run {
            if (structureReview) notes.`Record why none qualified`()
            return@tryWithExclusiveDirectory pending
        }

        val target = if (!structureReview) focus else focus.`Add to brief and reuse key:
            Compare equivalent models from entry through persistence, recovery and consumption.
            Derive state, merge transitions or replace cases with one invariant. Try to refute
            with two histories the smaller model conflates. Bugs are leads; helper extraction
            or fewer lines alone proves no gain`()
        val review = reviewTarget(repository, target)
        val lesson = review.`Which obligation disappeared or proved necessary? Credit cause
            and effect, not card count`(past.applicablePredictionFor(focus))
        val next = review.`Predict a removable rule in an unseen behavior and its refutation.
            Change direction after repeated local wins`(past)
        // Record scope, paths, pool, revision, reviewer receipts, lesson and next lead even without a card.
        if (structureReview) {
            val pick = if (!review.complete) null else review.`Consider source-backed proposals
                challenged by both seats on this revision, including one-sided findings. Subtract
                overlap across all five phases, grouped cards, prior reviews and live work.
                Honor holds and rejections. Pick at most one significant simplification net of
                migration, compatibility and operating costs`(board, past)
            val entry = notes.`Log thesis or why none; keep gaps resumable, no runners-up`(
                focus, review, lesson, next, pick)
            if (pick != null) presentStructure(pick, entry)
            return@tryWithExclusiveDirectory emptyList() // no automatic cards
        }
        val mayWrite = `Current grant permits Discussion writes`()
        val cards = if (review.complete && mayWrite) saveDiscussionEvidence(board, focus, review) else emptyList()
        notes.`Append once with finding map, blockers and any deferred handoffs.
            Complete only after review and all permitted writes are confirmed`(focus, review, lesson, next, cards)
        `Combine owned edits by saved revision; exclude uncertain writes and read-only matches`(pending, cards)
    } ?: return
    syncBoardChanges(*written) // never history, locks or later Planner edits
}

// Independent dialogue, not another reviewer or a bound Planner card.
// Unverified live: delivery and interrupted handoff recovery.
private fun presentStructure(pick: Proposal, entry: HistoryEntry) {
    val work = `Named session in original workspace: unique intent, board, pinned file:line evidence,
        reviewer receipts. First message: show both models on one example, invariant, what disappears
        or stays distinct, strongest objection, trade-offs and why this wins. Separate deductions
        from observations. Ask one concrete question. This brief grants no action.
        Only on explicit request to involve Planner (not mere agreement), recheck evidence and all
        five phases, then hand off once via Discussion. Self-archive only after explicit closure
        or confirmed handoff with no pending work`(pick, entry)
    if (!entry.`Recheck source, coverage and explicit session grant. Reserve topic/revision/intent
            durably or record existing session or blocker and decline`(work)) return
    val result = `Capture creation and first delivery or uncertainty without retry` {
        spawnSession(targetEnv = work.environment, work = work)
    }
    entry.`Save receipts or unresolved intent. Report link or gap; scanner never waits for user`(result)
}

// Read-only: no builds, tests, UI, public review or board edits. Caller owns selection/history/handoff.
// Unverified end to end: uncommitted delivery snapshots.
actual fun reviewTarget(repository: Path, target: ReviewTarget): Review {
    val focus = `Pin behavior at current source, card at its version and cited sources, or entire
        change at reproducible before/after (PR base/head or delivery ID, plan, applicable acceptance
        and both snapshots including uncommitted files and dependencies). Never substitute HEAD
        or another target`(repository, target)
    if (focus.incomplete) return `Report missing evidence without verdict`(focus)
    val review = `Reuse only identical objective, pinned versions, premises, method and independence`(focus) ?: run {
        val brief = `Pin read-only scope and grant. Use understandCodeModel from
            ~/.agents/skills/development-conventions/better-code-abstract.md. Include dynamic callers.
            Vary a rule to expose duplicated state, mappings or maintenance. Preserve observable
            distinctions; require file:line evidence for reachable faults or material savings`(focus)
        when {
            `Explicit dual review`(focus) -> crossCheck(brief, focus.priorReview)
            `Current reviewer meets assigned role and independence requirements`(focus) -> `Review directly`(brief)
            else -> `Recover assigned reviewer or dispatch one eligible reviewer once.
                If unavailable return a gap, never substitute an excluded owner`(focus, brief)
        }
    }
    return `Scope, verdict, gaps, evidence and receipts; incomplete if role, method or independence unmet.
        Separate unmet delivery conditions from independent issues. Group by cause; split only failures
        surviving the same fix. Drop low-value churn`(focus, review)
}

// Producer with Discussion grant only. Save receipts under history lock; Git outside it.
internal fun saveDiscussionEvidence(board: Path, focus: ReviewTarget, review: Review): List<SaveReceipt> {
    val resolved = review.`Require complete review. Return acceptance failures to owner; defer
        unauthorized writes. Keep independent defects and material simplifications`(board, focus).map { finding ->
        val match = board.resolveAcrossPhases(finding, focus.savedNames)
        if (match.writeUncertain) return@map finding.defer()
        val issue = `Subtract joint coverage by plans or verified delivery including grouped cards.
            Neither title nor closure proves coverage. Keep new evidence; planned isn't delivered`(finding, match)
        if (issue.isEmpty) return@map match.`Link covering cards read-only`()
        val target = match.`Find live card or confirmed write for exact finding`(issue)
        if (issue.onlyAddsEvidenceToExistingWork && target?.isEditableUnownedDiscussion != true)
            return@map issue.defer()
        if (target == null) return@map issue
        if (target.phase == Phase.Discussion && issue.addsEvidenceTo(target))
            target.tryWithFlock { `Append delta only if still editable unowned Discussion`(issue) }
        `Recover original receipt across phases; defer ambiguity`(board, target.fileName, issue)
    }
    val buckets = resolved.newFindings.`Count findings separately. Default one card each. In grouped
        scans isolate distinct user or frozen-contract decisions, then group by owner, module or
        write set within card budget`(focus)
    return resolved.existingReceipts + buckets.ready.map { group ->
        val card = board.createExclusiveDiscussion(
            focus.reserveOrReuseUniqueName(group, board.discussionNamePattern ?: "YYYY-MM-DD-title.md"),
            scope = `Behavior, sources and outcomes by stable finding ID`(group),
            script = "`Discuss the problem in Task State`()",
            state = `Snapshot and review receipts; per finding: evidence, counterexample or shared
                saving, impact, mustPreserve and resolvedPredecessor`(focus.origin, group))
        `Capture revision and receipt; recover conflicts or uncertainty across phases by reserved
            identity and original name`(board, card.fileName, group)
    } + buckets.overflow.map { it.deferWithEvidence() }
}
```
