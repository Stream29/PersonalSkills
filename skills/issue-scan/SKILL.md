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
        val focus = past.resumeUnblockedWork(board) ?: run {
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
            // Producer never fills a reviewer seat locally; missing or failed seats become `review.blockers`.
            // Spawn both fresh read-only reviewers in parallel via `kodex agent spawn`:
            // - Neon XHigh: online `agy` profile with `--acp-config model=gemini-4-neon --acp-config thought_level=xhigh`
            // - Astra Max: `code4ai` with `--model gpt-6.3-astra --reasoning-effort max`
            // Before both first passes return, share only focus entry, revision and scan criteria (no verdict or peer findings):
            //   paths = Trace one caller promise across live implementations, writers, consumers and closest existing primitive
            //   model = understandCodeModel(paths)
            //   cuts = Change one business rule -> shared maintenance sites, removable state/mapping/forwarding keeping observable distinctions
            //   effects = Two histories with same state/input needing different answers; other writers, cleanup, deadlines; removable same-branch work
            //   Check guards and dynamic callers; keep only reachable violations or material savings with exact file:line evidence.
            val reviewers = listOf(neon, astra.withReasoningEffort("max"))
            val sharedBrief = `Build neutral read-only review brief (focus, revision, scan criteria, no writes/builds/tests/re-delegation)`(
                repository, focus)
            // Run agent-preference `crossCheck` reusing only these two child IDs:
            // - Round 1: await both `completion_event_id`s via `kodex event await`.
            // - Round 2+: compact any high-context reviewer (`kodex agent compact --agent ID --resume false`) before `kodex agent submit`
            //   so `max` reasoning avoids upstream stream cutoffs. Do not re-await already-occurred `completion_event_id`; await ACP
            //   `current_stop_event_id` and mailbox completions, confirming idle state via `kodex agent status` (Responses tool awaits advance `turn_clock`).
            // - Peer-challenge all shared, one-sided and disputed claims against primary source; drop refuted false positives and narrow overclaims.
            crossCheck(reviewers, sharedBrief)
        }

        val issues = review.revalidateChangedEvidence(repository)
            .`Group all consumers and symptoms of one redundant rule. Split only independently surviving causes`()
        val cards = issues.map { issue ->
            val match = board.resolveAcrossPhases(issue, focus.savedNames)
            if (match.writeUncertain) return@map issue.defer()
            val card = match.liveOrConfirmedWrite ?: board.createExclusiveDiscussion(
                focus.reserveOrReuseUniqueName(issue, "YYYY-MM-DD-title.md"),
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
            pending = review.blockers + cards.deferred, completed = review.complete && cards.allConfirmed)
        `Combine pending and confirmed Discussion writes by saved revision; exclude read-only matches and uncertain writes`(pending, cards)
    } ?: return
    syncBoardChanges(*written) // Never include scan history, locks or subsequent Planner changes.
}
```
