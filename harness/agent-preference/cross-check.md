# Cross-Check

```kotlin
@file:Import("SKILL.md")

// Challenge defects and unnecessary complexity before implementation.
// Code delivery alone never triggers a second planning review.
actual fun crossCheck(subject: Subject, prior: Review?): Review {
    if (!`Full plan review or explicit dual-seat mandate for this target`(subject))
        return `Incomplete: missing mandate`(subject)

    // One owner per objective. No forks. Neither author nor coordinator counts.
    // Each reviewer investigates directly without re-delegating.
    // Both first passes use identical inputs, without proposed verdicts or peer hints.
    val pair = listOf(neon, astra).parallelMap { model ->
        `Recover original seat, assignment and result by objective. Spawn only on proven absence`(prior, model) {
            `kodex agent spawn: fresh read-only reviewer; investigate defects and removable layers directly`(
                model, subject.requirements, subject.artifact, subject.primaryEvidence
            )
        }.also { `Save ID and assignment receipt in owner's history immediately`(it) }
    }

    // Finish independent work first; await events, not status polls. New spawns supply
    // completion_event_id. For follow-ups reconcile before submit (compact --resume false
    // only if needed). Acceptance is not completion: the ID can still show the previous
    // result until turn_clock advances. Neither compaction nor stopped:<turn> proves delivery.
    // On input, timeout or disconnect reconcile, then wait only on unfinished assignments.
    var current = subject
    var known = prior?.stillValidFacts(subject) ?: subject.establishedFacts
    var round = `Resume or collect both matching passes before sharing findings`(pair, subject, prior)
    while (true) {
        if (round.missingReviewer) break // never fill locally or replace either ID
        // One-sided findings count too. Silence, consensus or coordinator dissent proves nothing.
        val next = `Accept or dismiss only after peer challenge and primary evidence of impact:
            reachable paths and guards for defects, equivalence or unreachability for deletions.
            Drop refuted claims; keep new, changed or inconclusive claims and rebuttals disputed`(round, known)
        val delta = `Semantic changes only`(known, next)
        known = next
        val (revised, affected) = `Apply confirmed authorized fixes and simplifications once per scope;
            invalidate affected claims. On read-only targets retain findings without edits`(current, known)
        current = revised
        if (affected.isEmpty() && known.disputes.isEmpty() && current.objectiveSatisfied(known))
            return `Final artifact, premises, both IDs, matching receipts and verified findings`(current, pair, known, round)
        val pending = `Only outstanding challenges, affected claims or unused decisive evidence
            within scope. Exclude settled, stalled, repeated or cycling work`(known, delta, affected, round)
        if (pending.isEmpty()) break
        round = `Reuse both IDs to challenge and recheck only this delta`(pair, current, pending)
    }
    return `Incomplete: report receipts, missing seats and open gaps`(current, pair, round, known)
}
```
