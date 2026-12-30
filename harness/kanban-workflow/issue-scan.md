# Issue Scan

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// One behavior or bounded invariant per run. A specified target goes directly to reviewTarget.
// Both modes share the external history (missing means empty), lock, source selection and review.
actual fun scanNextBehavior(repository: Path, board: Path, history: Path, structureReview: Boolean) {
    val lock = history.sibling(".${history.name}.issue-scan.lock")
    val written = lock.tryWithExclusiveDirectory(currentRun, reclaimOnlyIfOwnerFinished = true) {
        val notes = history.forRepository(repository)
        val pending = if (structureReview) emptyList() else
            `Recover earlier reserved effects and saved handoffs from prior receipts and saved names;
                require the same owned Discussion edits, not just a matching issue`(notes, board)
        if (!`Human mandate covers this repository, scope and scan cadence`())
            return@tryWithExclusiveDirectory pending
        if (structureReview) {
            // A change of mode does not authorize draining the old card queue.
            `Reconcile old card receipts read-only. Carry forward open reviews and user decisions, not card quotas`(notes, board)
            if (`An interrupted review-session handoff exists`(notes)) {
                `Recover only that intent by original creation and first-message receipts, including archived roots.
                    Update the same record and report its session or gap. Silence is not proof of noncreation; never resend`(notes)
                return@tryWithExclusiveDirectory emptyList()
            }
        }
        val past = notes.`Use prior notes and cards as evidence, not templates. Later corrections replace earlier conclusions`(
            board.changedEvidence(notes.linkedCards))
        val focus = past.resumeUnblockedWork(board, neon) ?: run {
            val active = past.pending + past.completed.`unchanged by git diff, worktree or confirmed premise since baseline revision`(repository, board)
            val pools = mapOf(
                "A" to repository.`Transfer failure or regression premises from board observations, real fixes and corroborated leads`(past.leads, board, exclude = active),
                "B" to repository.`Find recent large changes, high-churn scopes or prior scopes reopened by source changes since baseline`(past.completed, exclude = active),
                "C" to repository.`Pick one bounded cross-module invariant slice (isolation, resource/cancel cleanup, recovery/idempotency, storage/projection or duplicate rules)`(exclude = active),
            )
            pools.`Pin one complete behavior or bounded invariant before first review. Discount repeated local wins.
                For structureReview maximize the independent rules, state or handoffs a simpler model could
                remove after new machinery. Use pool rotation and module cooldown only to break ties.
                Otherwise rotate A->B->C, cool down a module after two consecutive rounds and prefer
                the largest real error or net maintenance saving`(past, structureReview)
        } ?: run {
            if (structureReview) notes.`Briefly record why no new scope qualified`()
            return@tryWithExclusiveDirectory pending
        }

        // Compression means fewer independent facts to maintain for the same observable behavior.
        val target = if (structureReview) focus.`Include this objective in the brief and reuse key:
            Compare today's model with a smaller one, from entry through persistence, recovery and consumption.
            Which state is derivable, which steps form one transition, which cases follow from one invariant?
            Show what can disappear, then try to refute it with two histories the new model cannot distinguish.
            Bugs are clues, not the deliverable. Neither extracting a helper nor cutting lines proves a gain`()
        else focus
        val review = reviewTarget(repository, target)
        val lesson = review.`Which obligation disappeared or proved necessary? Credit only a prior cause and effect, not card count or incidental wins`(
            past.applicablePredictionFor(focus))
        val next = review.`Predict a removable rule or state in an independent unseen behavior and what would refute it. Change direction after repeated local savings`(past)
        if (structureReview) {
            // The scanner owns selection and handoff, never the human decision or a Discussion write.
            val pick = if (!review.complete) null else review.`Compare only source-backed structural alternatives
                challenged by both independent seats on this revision, including one-sided proposals.
                Subtract joint coverage across all five phases, including grouped cards, prior reviews and live work.
                Honor holds and rejections. Pick at most one thesis by net complexity removed after migration,
                compatibility and operating costs. If none merits the user's attention, stop at history`(board, past)
            val entry = notes.`Record one run: scope, paths, pool, revision, reviewer receipts, lesson and next lead.
                Keep incomplete reviews resumable; otherwise record the thesis or why none qualified.
                No queue of runners-up`(focus, review, lesson, next, pick)
            if (pick != null) presentStructure(pick, entry)
            return@tryWithExclusiveDirectory emptyList()
        }

        val mayWrite = `The current mandate permits Discussion writes`()
        val cards = if (review.complete && mayWrite) saveDiscussionEvidence(board, focus, review) else emptyList()
        val deferred = if (mayWrite) cards.deferred else emptyList()
        val completed = review.complete && (!mayWrite || cards.allConfirmed)
        notes.`Append once, even without a card. Keep the lesson, seed pool, scope paths, baseline revision, finding-to-card map and unhanded-off findings`(
            focus.entry, focus.seedPool, focus.paths, review.revision, lesson, next, cards.findingMap,
            reviewers = review.assignmentReceipts, pending = review.blockers + deferred,
            completed = completed)
        `Combine pending and confirmed Discussion writes by saved revision; exclude read-only matches and uncertain writes`(pending, cards)
    } ?: return
    syncBoardChanges(*written) // Never include scan history, locks or subsequent Planner changes.
}

// Independent user dialogue, not a third reviewer or reviewIssue (which requires a bound Planner card).
// Unverified live: session delivery and interrupted handoff recovery.
private fun presentStructure(pick: Proposal, entry: HistoryEntry) {
    val work = `Prepare a named Session in the original workspace. Give it a unique intent ID, board,
        pinned evidence (file:line), reviewer receipts and this first-message assignment:
        Show both models on one example, the invariant, what disappears, what must stay distinct,
        the strongest objection, trade-offs and why this beats the alternatives. Distinguish deductions
        from observations. Ask the user one concrete question here. The brief itself grants no action.
        Only if the user explicitly asks for Planner handoff, recheck evidence and all five phases,
        then hand off this topic once via Discussion. Agreement alone is not that request.
        Archive yourself only after explicit closure or confirmed handoff with no outstanding work`(pick, entry)
    if (!entry.`Recheck source, coverage and explicit session grant. Reserve this topic, revision and intent
            durably before spawn, or record the existing session or blocker and decline`(work)) return
    val result = `Capture creation and first delivery, including uncertain outcomes, without retry` {
        spawnSession(targetEnv = work.environment, work = work)
    }
    entry.`Save the matching receipts or unresolved intent. Report the session link or gap;
        never wait for the human decision in the scanner`(result)
}

// Read-only. The caller owns selection, history and any handoff. No builds, tests, UI or public review.
// No board writer for this entry. Unverified end to end: uncommitted delivery snapshots.
actual fun reviewTarget(repository: Path, target: ReviewTarget): Review {
    val focus = `Pin exactly the requested scope. For a behavior use the current source revision; no
        prior version required. For a named card use its version and cited sources. For a change require
        reproducible before/after sources: PR base and head, or the exact delivery ID, plan, any applicable
        agreed acceptance evidence and snapshots including uncommitted files and dependencies. Cover the entire
        requested change. Never substitute another version, the live tree or an unrelated topic`(repository, target)
    if (focus.incomplete) return `Report missing evidence to the caller; no verdict`(focus)
    // Reuse requires the same objective, pinned revision (delivery ID and both snapshot identities, never just Git HEAD),
    // premises, review method and independence requirements.
    val review = `Reuse a review matching target, premises, method and independence requirements`(focus) ?: run {
        val brief = `Pin the read-only target and review mandate.
            Apply understandCodeModel from ~/.agents/skills/development-conventions/better-code-abstract.md.
            Trace promises through writers, consumers, guards, cleanup, deadlines and dynamic callers.
            Vary one rule to expose duplicate maintenance, state, mappings or removable layers.
            Preserve observable distinctions and compare histories needing different answers;
            require file:line evidence for reachable errors or material structural simplifications—drop
            low-value local micro-optimizations on stable code that add churn without fixing a real error
            or removing meaningful complexity`(focus)
        when {
            `Dual-seat review was explicitly requested`(focus) ->
                crossCheck(brief, focus.priorReview)
            `The current reviewer satisfies the assigned role and independence requirements`(focus) ->
                `Review the assigned target directly`(brief)
            else ->
                `Recover the assigned independent reviewer or dispatch one eligible reviewer once.
                    Return a gap if unavailable; never substitute an excluded owner`(focus, brief)
        }
    }
    return `Return scope covered, verdict, gaps, primary evidence and assignment receipts; judge completion
        by the assigned method and independence requirements (mark incomplete when unsatisfied). Distinguish
        unmet agreed delivery conditions from independent issues. Group witnesses by cause; split only
        failures that would survive the same fix`(focus, review)
}

// Only a Producer with a Discussion grant calls this. Save receipts before releasing its history lock;
// syncBoardChanges outside the lock only for its own confirmed edits, including interrupted handoffs.
internal fun saveDiscussionEvidence(board: Path, focus: ReviewTarget, review: Review): List<SaveReceipt> {
    val resolved = review.`Require a complete review for this target. Defer unauthorized writes. Return acceptance
        failures to the owner; drop low-value local micro-optimizations on stable code; only independent
        real defects or material simplifications enter Discussion`(board, focus).map { finding ->
        val match = board.resolveAcrossPhases(finding, focus.savedNames)
        if (match.writeUncertain) return@map finding.defer()
        val issue = `Subtract effects jointly covered by current plans or verified delivery (including items inside
            grouped cards), not by title or closure. Keep new evidence and failures surviving those fixes; planned is not delivered`(finding, match)
        if (issue.isEmpty) return@map match.`Link covering cards read-only`()
        val target = match.`Find a live card or confirmed write for this exact finding, not a related symptom`(issue)
        if (issue.onlyAddsEvidenceToExistingWork && target?.isEditableUnownedDiscussion != true) return@map issue.defer()
        if (target != null && issue.addsEvidenceTo(target) && target.phase == Phase.Discussion) target.tryWithFlock {
            `Append only the finding difference if still an editable unowned Discussion`(issue)
        }
        target?.let { `Consume save receipt and recover across phases on ambiguity`(board, it.fileName, issue) } ?: issue
    }
    // Count new findings independently of card count. For grouped scans, isolate distinct user choices or
    // frozen-contract changes first, then coalesce remaining findings by shared owner, module or write-set
    // within the assigned card budget; hold overflow groups with full evidence in history for next-run handoff.
    val buckets = resolved.newFindings.`Group by decision/approval boundary first, then cohesive owner or module
        within focus.cardBudget; keep caller's one-per-issue default outside grouped scans`(focus)
    return resolved.existingReceipts + buckets.ready.map { group ->
        val card = board.createExclusiveDiscussion(
            focus.reserveOrReuseUniqueName(group, board.discussionNamePattern ?: "YYYY-MM-DD-title.md"),
            scope = `List affected behavior, evidence sources and per-finding outcomes with stable IDs`(group),
            script = "`Discuss the problem in Task State`()",
            state = `Give the planner shared snapshot/review receipts plus per-finding evidence, counterexample or
                shared-change saving, impact, mustPreserve and resolvedPredecessor`(focus.origin, group))
        `Consume save receipt and revision; recover across phases by original filename and reserved identity on missing receipt, conflict or ambiguous move`(board, card.fileName, group)
    } + buckets.overflow.map { it.deferWithEvidence() }
}
```
