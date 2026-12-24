---
name: issue-scan
description: Review one new behavior for code that can disappear through reuse or a simpler model, even when behavior is correct. Also catch model errors and significant runtime waste. Hand evidence to kanban Discussion.
---

# Issue Scan

```kotlin
@file:Import("../../harness/kanban-workflow/SKILL.md")
@file:Import("../../harness/agent-preference/SKILL.md")
@file:Import("../better-code-abstract/SKILL.md")

// Producer runs one source review per trigger. No tests, builds or UI.
// Write only history, its lock and authorized Discussion cards; subagents stay strictly read-only.
fun scanNextBehavior(repository: Path, board: Path, history: Path) {
    val lock = history.sibling(".${history.name}.issue-scan.lock")
    val written = lock.tryWithExclusiveDirectory(currentRun, reclaimOnlyIfOwnerFinished = true) {
        val notes = history.forRepository(repository)
        val pending = `Recover this producer's unfinished handoffs from prior receipts and saved names;
            require the same owned Discussion edits, not just a matching issue`(notes, board)
        val past = notes.`Use prior notes and cards as evidence, not templates. Later corrections replace earlier conclusions`(
            board.changedEvidence(notes.linkedCards))
        val firstSeat = neon.withFallback(deepseek) { receipt ->
            receipt.`Neon confirmed unavailable or quota refusal still in force; never infer from a timeout or unknown receipt`()
        }
        val focus = past.resumeUnblockedWork(board, firstSeat) ?: run {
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

        val review = focus.reuseReviewIfSourceUnchangedOr {
            // Inline agent-preference.crossCheck with this pair instead of its default pair.
            val reviewers = listOf(firstSeat, astra.withReasoningEffort("max"))
            val prior = focus.`Reconcile original assignments and receipts; keep valid work and any active replacement`()
            // Only a confirmed unavailable Neon may be replaced, including mid-review. Record why and both IDs.
            // DeepSeek Flash Max starts blind on the same revision; keep Astra's ID and valid pass.
            // Keep the replacement through peer challenge. Prefer Neon again for new work after recovery.
            // Before both first passes return, share only focus entry, revision and scan criteria (no verdict or peer findings):
            //   paths = Trace one caller promise across live implementations, writers, consumers and closest existing primitive
            //   model = understandCodeModel(paths)
            //   cuts = Change one business rule -> shared maintenance sites, removable state/mapping/forwarding keeping observable distinctions
            //   effects = Two histories with same state/input needing different answers; other writers, cleanup, deadlines; removable same-branch work
            //   Check guards and dynamic callers; keep only reachable violations or material savings with exact file:line evidence.
            val sharedBrief = `Build neutral read-only brief (focus, revision, scan criteria, no writes/builds/tests/UI).
                Explicit user assignment: even DeepSeek reviews directly here, no dialogue relay or re-delegation`(
                repository, focus)
            // Spawn missing seats in parallel via `kodex agent spawn`; await fresh completion_event_ids via await_event.
            // - Round 2+: compact any high-context reviewer (`kodex agent compact --agent ID --resume false`) before `kodex agent submit`
            //   so `max` reasoning avoids upstream stream cutoffs. Do not re-await already-occurred `completion_event_id`; await ACP
            //   `current_stop_event_id` and mailbox completions, confirming idle state via `kodex agent status` (Responses tool awaits advance `turn_clock`).
            // - Peer-challenge all shared, one-sided and disputed claims against primary source; drop refuted false positives and narrow overclaims.
            crossCheck(subject = sharedBrief, prior = prior, pair = reviewers)
        }

        // No Producer substitution or handoff without both independent passes and peer challenge.
        val issues = if (!review.complete) emptyList() else review.revalidateChangedEvidence(repository)
            .`Group witnesses of one missing, broken or repeated rule across consumers. Would fixing that
                rule leave a separate failure? Split only independently surviving causes`()
        val cards = issues.map { finding ->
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
            val card = target ?: board.createExclusiveDiscussion(
                focus.reserveOrReuseUniqueName(issue, "YYYY-MM-DD-title.md"),
                scope = `Describe the affected behavior, evidence sources and expected outcome`(issue),
                script = "`Discuss the problem in Task State`()",
                state = `Give the planner evidence, not a proposed plan`(
                    issue.revision, issue.decisiveLines,
                    issue.`Show one shared change, current maintenance sites, sufficient rule, what disappears and what stays`()
                        ?: issue.`Show the shortest counterexample or same-branch cost comparison`(),
                    issue.impact, issue.mustPreserve, match.resolvedPredecessor))
            if (issue.addsEvidenceTo(card) && card.phase == Phase.Discussion) card.tryWithFlock {
                `Append only the difference if still an editable unowned Discussion`(issue)
            }
            board.confirmEvidenceAcrossPhasesOrDefer(card.fileName, issue)
        }
        val lesson = review.`Which obligation disappeared or proved necessary? Credit only a prior cause and effect, not card count or incidental wins`(
            past.applicablePredictionFor(focus))
        val next = review.`Predict a removable rule or state in an independent unseen behavior and what would refute it. Change direction after repeated local savings`(past)
        notes.`Append once, even without a card. Keep the lesson, not the investigation`(focus.entry, review.revision, lesson, next, cards.names,
            reviewers = review.assignmentReceipts, pending = review.blockers + cards.deferred,
            completed = review.complete && cards.allConfirmed)
        `Combine pending and confirmed Discussion writes by saved revision; exclude read-only matches and uncertain writes`(pending, cards)
    } ?: return
    syncBoardChanges(*written) // Never include scan history, locks or subsequent Planner changes.
}
```
