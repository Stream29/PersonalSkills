---
name: issue-scan
description: Scan one unreviewed behavior for model errors, duplicated rules or cheaper equivalents. Learn where to look next and send supported findings to kanban Discussion.
---

# Issue Scan

```kotlin
@file:Import("../../harness/kanban-workflow/SKILL.md")
@file:Import("../better-code-abstract/SKILL.md")

// One source review per trigger. No tests, builds or UI. Write only history, its lock and authorized Discussion cards.
fun scanNextBehavior(repository: Path, board: Path, history: Path) {
    val lock = history.sibling(".${history.name}.issue-scan.lock")
    lock.tryWithExclusiveDirectory(currentRun, reclaimOnlyIfOwnerFinished = true) {
        val notes = history.forRepository(repository)
        val past = notes.`Use prior notes and cards as evidence, not templates. Later corrections replace earlier conclusions`(
            board.changedEvidence(notes.linkedCards))
        val focus = past.resumeUnblockedWork(board) ?: run {
            val unseen = repository.sampleEntries(excludeSameBehavior = past.completed + past.pending)
            if (unseen.isEmpty()) return
            val transfer = `Where else would a previous cause predict a different outcome?`(unseen, past.leads, board.relevantFixes)
            val explore = `Find a promise split across owners, a rule edited twice or work mostly discarded`(unseen)
            `Pick one consequential question a short trace can settle; explore on ties`(transfer, explore,
                favor = past.predictionsCorroboratedAcrossIndependentBehaviors,
                avoid = past.disprovedOrRepeatedlyWeakUnlessPremiseChanged) ?: return
        }

        val review = focus.reuseReviewIfSourceUnchangedOr {
            val path = `Trace a real request to its consumer. Infer the promise from the caller, not the implementation`(repository, focus.entry)
            val model = understandCodeModel(path)
            val leads = model.`Follow the most revealing contrast, not a checklist`(
                "Same observed state, same next input, different required answers? Show the two shortest histories.",
                "Different internal states? Can any legal next steps distinguish them, even on retry or replay? If not, merge them on paper.",
                "Who else changes the same state? Compare what a caller can read just after return with what it sees after cleanup.",
                "If serialization rules out the race, who else waits and whose deadline can expire?",
                "A check seems missing? Compare both paths from their callers. If both enforce it, how many places must change the rule?",
                "Work backwards from the output. Who already computed it? Which reads, copies or passes could disappear?"
            )
            leads.`Try to refute the claim with concrete inputs, caller guards, business differences, dynamic use and recovery`(path)
                .`Keep only reachable violations or cheaper equivalents. Count work on the same branch; qualify unknown callers`()
        }

        val issues = review.revalidateChangedEvidence(repository).`Separate problems if fixing one leaves the other intact`()
        val cards = issues.map { issue ->
            val match = board.resolveAcrossPhases(issue, focus.savedNames)
            if (match.writeUncertain) return@map issue.defer()
            val card = match.liveOrConfirmedWrite ?: board.createExclusiveDiscussion(
                focus.reserveOrReuseUniqueName(issue, "YYYY-MM-DD-title.md"),
                script = "`Discuss the problem in Task State`()",
                state = `Give the planner the shortest counterexample or cost comparison, not a proposed plan`(
                    issue.revision, issue.decisiveLines, issue.trigger, issue.actual, issue.requiredOrCheaperEquivalent,
                    issue.impact, issue.mustPreserve, match.resolvedPredecessor))
            if (issue.addsEvidenceTo(card) && card.phase == Phase.Discussion) card.tryWithFlock {
                `Append only the difference if still an editable unowned Discussion`(issue)
            }
            board.confirmEvidenceAcrossPhasesOrDefer(card.fileName, issue)
        }
        val lesson = review.`What changed the diagnosis? Credit only a prior prediction matching both cause and effect`(
            past.applicablePredictionFor(focus))
        val next = review.`Turn a transferable finding or surprise into a question for an unseen entry: when X, expect Y because Z`()
        notes.`Append once, even without a card. Keep the lesson, not the investigation`(focus.entry, review.revision, lesson, next, cards.names,
            pending = review.blockers + cards.deferred, completed = review.complete && cards.allConfirmed)
    }
}
```
