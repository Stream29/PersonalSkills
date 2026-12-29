# Issue Scan

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Under an explicit scan mandate, select and review one behavior.
// A scheduled run must match its repository, scope and cadence.
// A specified target goes directly to reviewTarget.
// Write only the assigned external history, its lock and authorized Discussion cards.
actual fun scanNextBehavior(repository: Path, board: Path, history: Path) {
    val lock = history.sibling(".${history.name}.issue-scan.lock")
    val written = lock.tryWithExclusiveDirectory(currentRun, reclaimOnlyIfOwnerFinished = true) {
        val notes = history.forRepository(repository)
        val pending = `Recover earlier reserved effects and saved handoffs from prior receipts and saved names;
            require the same owned Discussion edits, not just a matching issue`(notes, board)
        if (!`Human mandate covers this repository, scope and scan cadence`())
            return@tryWithExclusiveDirectory pending
        val past = notes.`Use prior notes and cards as evidence, not templates. Later corrections replace earlier conclusions`(
            board.changedEvidence(notes.linkedCards))
        val focus = past.resumeUnblockedWork(board, neon) ?: run {
            val covered = past.completed + past.pending
            val fresh = repository.`Find one requirement edited in lockstep, parallel implementations of a transition, or state kept in sync with its source`(
                excludeSameBehavior = covered)
            val learned = repository.`Transfer prior causes to unseen behaviors, not just adjacent endpoints`(
                past.leads, board.relevantFixes, excludeSameBehavior = covered,
                favor = past.predictionsCorroboratedAcrossIndependentBehaviors,
                avoid = past.disprovedOrRepeatedlyWeakUnlessPremiseChanged)
            (fresh + learned).filter { it.`Could an independently maintained rule, representation or layer disappear?`() }
                .`Pick the largest plausible maintenance saving after new glue; prefer fresh mechanisms on ties`()
                ?: repository.sampleEntries(excludeSameBehavior = covered)
                    .`Pick a consequential model error or cheaper equivalent; discount repeats of recent local wins`(learned)
                ?: return@tryWithExclusiveDirectory pending
        }

        val review = reviewTarget(repository, focus)
        val mayWrite = `The current mandate permits Discussion writes`()
        val cards = if (review.complete && mayWrite) saveDiscussionEvidence(board, focus, review) else emptyList()
        val deferred = if (mayWrite) cards.deferred else emptyList()
        val completed = review.complete && (!mayWrite || cards.allConfirmed)
        val lesson = review.`Which obligation disappeared or proved necessary? Credit only a prior cause and effect, not card count or incidental wins`(
            past.applicablePredictionFor(focus))
        val next = review.`Predict a removable rule or state in an independent unseen behavior and what would refute it. Change direction after repeated local savings`(past)
        notes.`Append once, even without a card. Keep the lesson, not the investigation`(focus.entry, review.revision, lesson, next, cards.names,
            reviewers = review.assignmentReceipts, pending = review.blockers + deferred,
            completed = completed)
        `Combine pending and confirmed Discussion writes by saved revision; exclude read-only matches and uncertain writes`(pending, cards)
    } ?: return
    syncBoardChanges(*written) // Never include scan history, locks or subsequent Planner changes.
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
            require file:line evidence for reachable errors or material savings`(focus)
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
internal fun saveDiscussionEvidence(board: Path, focus: ReviewTarget, review: Review) =
    review.`Require a complete review for this target. Defer unauthorized writes. Return acceptance
        failures to the owner; only independent findings enter Discussion`(board, focus)
        .map { finding ->
            val match = board.resolveAcrossPhases(finding, focus.savedNames)
            if (match.writeUncertain) return@map finding.defer()
            val issue = `Subtract effects jointly covered by current plans or verified delivery, not by title
                or closure. Keep new evidence and any failure that survives those fixes. Record covering
                revisions for recheck on change; planned is not delivered`(finding, match)
            if (issue.isEmpty) return@map match.`Link covering cards read-only`()
            val target = match.`Find a live card or confirmed write for this remainder, not a related symptom`(issue)
            if (issue.onlyAddsEvidenceToExistingWork && target?.isEditableUnownedDiscussion != true)
                return@map issue.defer()
            // Only a new cause, independent remainder or demonstrated failed fix can reach creation.
            // Apply the project's naming and provenance rules so the designated Planner can recognize the card.
            val card = target ?: board.createExclusiveDiscussion(
                focus.reserveOrReuseUniqueName(issue, board.discussionNamePattern ?: "YYYY-MM-DD-title.md"),
                scope = `Describe the affected behavior, evidence sources and expected outcome`(issue),
                script = "`Discuss the problem in Task State`()",
                state = `Give the planner evidence, not a proposed plan`(
                    focus.origin, issue.revision, issue.decisiveLines,
                    issue.`Show one shared change, current maintenance sites, sufficient rule, what disappears and what stays`()
                        ?: issue.`Show the shortest counterexample or same-branch cost comparison`(),
                    issue.impact, issue.mustPreserve, match.resolvedPredecessor))
            if (issue.addsEvidenceTo(card) && card.phase == Phase.Discussion) card.tryWithFlock {
                `Append only the difference if still an editable unowned Discussion`(issue)
            }
            `Consume a conclusive save receipt and revision directly; recover across phases by original filename and reserved identity only on missing receipt, conflict or ambiguous move`(board, card.fileName, issue)
        }
```
