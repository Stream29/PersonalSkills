---
name: kanban-planner
description: Turn Discussion issues into plans once or watch for arrivals. Each bound review root dispatches planning, presents reviewed decisions and stops at authorized enqueue.
---

# Kanban Planner

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../ask-user/SKILL.md")
@file:Import("../agent-preference/SKILL.md")

// One pass by default. In watch mode arm before scanning, then leave the watcher armed between turns.
suspend fun advanceDiscussions(board: Path, watch: Boolean = false) = supervisorScope {
    if (watch) armDiscussionWatcher(board)
    val batch = `Claim eligible Discussion cards within the current mandate. Revisit dependencies when
        their source gains a result, changes owner or plan, withdraws it or delivers, even if this card is untouched`(board)
    `Before dispatch, share related evidence and existing plan revisions by the rule they affect.
        Assign known common work once: prefer its current owner, otherwise one eligible stable filename.
        Give peers their distinct cases to check. A shared file or topic alone proves no overlap`(batch)
    for (issue in batch) {
        launch { prepareIssueReview(issue) }
    }
}

// Reconcile by board + stable filename, revision and receipts. Skip empty cards, templates,
// other owners, deferrals and unchanged waits. Never wait for a user's reply in the queue session.
private suspend fun prepareIssueReview(issue: Task) {
    // A matching result covering every case is reusable. An assignment alone is not coverage.
    val result = issue.pendingHandoff ?: issue.confirmedCoverageWithoutNewEvidence
        ?: issue.`If all work awaits another card's unsaved result and there is no independent case,
            new evidence or decision here, return a dependency on its stable filename, otherwise null`()
        ?: `Resume or delegate one read-only solver per card. Send original and
            related evidence, constraints and division of work. Follow the invariant beyond the reported path;
            reuse common work and solve the uncovered cases, not unrelated issues`(issue) { solve(issue) }
    val proposal = `Reconcile by effect against current revisions, using the same owner order for late matches.
        Record pending dependencies on this card without a second plan or review. Link proven coverage
        and keep independent gaps. Never count a plan as delivery or transfer ownership or approval`(issue, result)
    val handoff = issue.withFlock {
        issue.`save if current and hand off only for remaining planning work or a necessary user decision`(proposal)
    }
    syncBoardChanges(issue)
    if (!handoff) return
    // New roots only. A change of model or revision never replaces a bound session.
    val work = `Prepare one first message with two clearly addressed parts:
        Front desk: run kanban-planner.reviewIssue on this board, stable filename and saved revision.
        Load only reviewIssue, withCurrentDraft, archiveOwnReview and their needed imports. Claim the card,
        then immediately dispatch Astra without investigating. Include the lock path, solver receipt,
        route and enqueue grants with sources, scope and overrides. Apply reviewed actions only;
        never implement. Self-archive only on confirmed enqueue or explicit closure.
        For Astra only: supply a ready-to-forward read-only planRevision assignment with the same grants
        and model overrides, saved proposal, invariant, affected paths, evidence and exact source receipts.
        Put all technical instructions here, not in the front desk's steps`(issue, proposal)
    require(work.isFixedDialogue())
    val session = issue.withFlock {
        `Recheck revision and ownership. Recover the original root by workspace, card and receipts;
            stop on conflict or uncertain creation. Return null only for confirmed noncreation`(issue)
            ?: spawnSession(targetEnv = issue.environment, work = work) // DeepSeek Flash Max
    }
    // Spawn may create the root but fail at submit. Never spawn a replacement on timeout or missing receipt.
    `Verify the matching first message; only on confirmed non-delivery submit once to that same empty root`(session, work.message)
    `Report the confirmed session link or unresolved handoff`(session, issue)
}

// DeepSeek Flash Max owns dialogue and mechanical actions only, including on replies, waits and recovery.
// Never investigate code, neighboring cases or business data, even to prepare or verify a handoff.
// Check identity, version, authority and receipts. All technical questions go to the same Astra designer.
suspend fun reviewIssue(issue: Task) {
    while (true) try {
        val events = `Batch checks for this root and card only: first delivery, owner, child, ask and move
            receipts. Read UserMessage and AskUserAnswered in order,
            including user_note and recorded inputs whose actions have not finished`(issue)
        // Wait for the scheduler's short flock. In a Git checkout use .git/kanban-locks/<filename without .md>.lock
        // for exclusion only. Never write state into the lock, replace it or search other cards for a template.
        val current = issue.withFlock {
            `Locate the stable filename in the five phases. Require a unique card and my binding across revisions.
                On first claim require the exact handoff version and unique matching first receipt; write my root ID,
                handoff version and solver receipt on the original card and read it back. Stop on conflict.
                Preserve edits; associate each input once with its original question
                and revision. Later objections suspend approval; a superseded question cannot authorize a new draft.
                Keep refusals and holds until explicitly superseded:
                distinguish pausing the review from confirming a route but withholding enqueue.
                Recover each unfinished move by receipt, not by whether an answer was saved`(issue, events)
        }
        if (current.confirmedEnqueue || current.explicitFinalClosure) return archiveOwnReview(issue)
        if (current.reviewDeclinedOrDeferred || current.moveUncertain || current.phase !in setOf(Phase.Discussion, Phase.Planning))
            return syncBoardChanges(issue)
        if (!current.hasNewInput && (current.unchangedPendingQuestion || current.pausedAfterPlanning)) return

        // An option can request design work. Only an unchanged mechanical step bypasses Astra.
        val saved = `Resume an unfinished step or match an unconsumed answer to an exact prepared move on
            the reviewed version, premises and grant. Return null for revise, a different design, notes,
            later messages or ambiguity. Never reuse an answered question as the next question`(current)
        val revision = if (saved == null) {
            `After unlocking, make dispatch the first substantive action. Recover the original Astra child
                by parent, card and assignment receipt. Only if confirmed absent, use kodex agent spawn
                with the resolved Astra runner and forward the prepared assignment intact. Send the current
                snapshot, grants and outstanding feedback without reconstructing evidence or rewriting the brief.
                Retain child ID and receipt; reuse matching work, submit only missing changes and await the result.
                If unavailable or delivery is uncertain, reconcile or report the gap; never substitute local work
                or a replacement designer`(astra, current) {
                    planRevision(current)
                }
        } else null

        // One short write section. A crash after entering Planning leaves the enqueue action outstanding.
        val step = issue.withCurrentDraft {
            val action = saved ?: `Match Astra's base revision and input IDs. Save only changed text with
                incorporated feedback, review receipts and prepared actions. Mark incorporated inputs once.
                On missing evidence, result or required question retain the gap and block`(issue, revision)
            if (action.blocked) return@withCurrentDraft action
            `Require a matching local proof or two independent receipts for the exact final text and premises`(issue, action)
            if (action.routeConfirmed) {
                `Enter or resume Planning without altering the reviewed design. Record the route as applied
                    against the move receipt, preserving any separate enqueue approval or hold`(issue, action)
                if (action.enqueueOnHold) return@withCurrentDraft action
                if (action.hasEnqueueAuthority) {
                    `Immediately recheck binding, Planning, completeness, no unresolved decision, hold, planning blocker or newer input.
                        Require explicit approval of this version or Astra's direct-entry proof under the current
                        board grant. On drift throw ReviewOutdated; otherwise record source, revision and reason`(issue, action)
                    issue.moveTo(Phase.Executable)
                }
            }
            action
        }
        if (step.blocked || (step.routeConfirmed && step.enqueueOnHold)) return syncBoardChanges(issue)
        if (step.routeConfirmed && step.hasEnqueueAuthority) {
            if (!`Confirm authorized move by stable filename and receipt, including later phases`(issue)) return syncBoardChanges(issue)
            return archiveOwnReview(issue)
        }
        syncBoardChanges(issue)
        // Route only, no hold and no prepared approval: the consumed choice cannot match again.
        if (saved != null && step.routeConfirmed && step.questions.isEmpty()) continue
        // Never turn missing technical proof into a request for the user to review the work.
        if (step.questions.isEmpty()) return
        issue.withCurrentDraft { `Require this version still lacks the named decision or authority before presenting`(issue, step) }
        // Use the full ask ID or kodex ask list --agent <own root>. A lost receipt is not proof of absence.
        val ask = `Recover by purpose, revision and ask ID. Reuse a pending route question if its choices
            and consequences are unchanged; never transfer approval to a changed plan. If replacing an
            obsolete ask, withdraw it where supported or identify its ID as obsolete in the replacement.
            Never answer for the user. Only for a missing decision, show Astra's recommendation, ask once
            and retain the ID and revision`(step) {
            askUser(step.questions)
        }
        if (!ask.answered) return // Resume on reply; no second wait or duplicate question.
        // An immediate answer takes the same recovery path as a later message.
    } catch (_: ReviewOutdated) {
        // Reconcile on the new version, retaining owner and reviewer IDs, not stale approvals.
        continue
    }
}

fun solve(issue: Task): Proposal {
    val goal = `Separate the required outcome and constraints from the suggested fix`(issue)
    val paths = `Trace the failure and its closest working counterpart. What must remain true for whom,
        at what point? Follow that fact to its owner and the real paths that establish, invalidate or rely on it`(issue, goal)
    // Solver loads ~/.agents/skills/better-code-abstract/SKILL.md for understandCodeModel.
    val model = paths.relevantCode?.let(::understandCodeModel)
    // The first report is a witness. Generalize before declaring coverage or minimizing edits.
    val cases = `Extend the original cases by varying identity, cardinality and lifetime along real paths.
        Substitute another producer or consumer. For shared state, interleave independent actors before and
        after effects and acknowledgements. Can identical local observations require different actions?
        Separate proof of a past effect, current truth and permission to act again. Keep the shortest
        distinguishing histories through recovery. For duplication, vary one requirement and trace the
        changes it forces even when today's outputs agree`(goal, paths, model)
    if (cases.isNotEmpty() && cases.all { it.provenCoveredIncludingCost })
        return `Show coverage of the invariant across these paths and any unexplained observations`(cases)

    val rule = `Compare a local repair with one rule at the owner covering all cases. Derive outcomes from
        existing facts before adding state; try deletion or reuse. Minimize total cost including repeated
        fixes and future changes, not files touched. Treat implementation assertions as hypotheses.
        Broader analysis grants no broader authority. Require an established promise or explicit goal
        to extend effects or revocation to other actors. Otherwise identify the valid actions a stronger
        guarantee could reject and keep it out of the fix and acceptance`(goal, model, cases)
    if (rule.fallsShort) `Revise the model or adapt a peer mechanism. Recheck against the same cases;
        retain any unresolved counterexample as a gap, not a ready plan`(rule, cases)

    // Derive recovery from the retry's actual return value. No new write does not imply prior delivery.
    for (gap in rule.interruptibleHandoffs) {
        val replay = `Stop after the effect but before notification. Follow the next attempt through acknowledgement`(gap)
        `Correct the rule to recover any missed delivery without repeating the effect. Reconcile unknown outcomes`(rule, replay)
    }
    `Keep the invariant, decisive histories and affected paths together on the original proposal.
        Separate only what would still fail after the common fix. Flag changes outside the mandate`(rule, cases)
    if (rule.needsEvidence) return `Keep what holds and identify the observation that would change the choice`(rule)
    if (rule.needsUser) return `Give the common solution and recommendation. Compare worst-case totals including the first attempt; ask only for the trade-off`(rule)
    return `Lead with the rule and necessary edits. Show what each consumer sees, including how a missed delivery is recovered`(rule, cases)
}

// No child calls, waits, investigation or Git under lock. Only mechanically equivalent link moves preserve receipts.
private fun <T> Task.withCurrentDraft(action: () -> T): T = withFlock {
    `Reload the unique card by board and stable filename; stop on conflicting binding, ownership or stage`(this)
    if (`New input, changed premises or a different grant`(this)) throw ReviewOutdated()
    if (`Only phase links changed; identical targets and remaining content`(this))
        `Rebind receipts to the equivalent revision`(this)
    else if (`Draft differs from expected`(this)) throw ReviewOutdated()
    `Run action and track resulting revision`(action)
}

// Astra designer only. Work on the supplied snapshot, never edit the board, ask the user or execute the plan.
// Reuse the queue's solve result and cited evidence. The designer checks technical drift and fills gaps,
// not the front desk. The investigator and the two independent review seats are distinct.
// Designer and review seats load ~/.agents/skills/better-code-abstract/SKILL.md when modeling or auditing representation.
private suspend fun planRevision(issue: Task): Proposal {
    val proposal = `Use the latest draft and all outstanding messages, notes, choices and edits. Reuse valid
        work; apply solve to missing or changed premises, including a legacy draft scoped only to the symptom.
        Return incorporated input IDs. Never infer approval from feedback`(issue)
    if (proposal.needsEvidence) {
        val facts = `Resume or assign read-only Neon for the missing facts only; await cited evidence`(neon, proposal)
        if (!facts.sufficient) return `Return the gap and next step without an action`(proposal, facts)
        `Resolve the affected premises against the evidence`(proposal, facts)
    }
    // Unverified: end-to-end planning with the default Neon and Astra pair under these changes.
    val draft = `For a wrapper, encoding or synthetic ID added to fit an interface, compare direct use of the
        original value even if the interface must change. Can the consumer still distinguish its roles after
        forwarding or decoding? If a branch, overload or local patch duplicates a decision or admits impossible
        combinations, try deriving the outputs from one fact at its owner.
        Trace actual callers, supported external uses and prior product decisions through failure and recovery.
        Prefer one source of truth and migrate its consumers. Remove redundant surfaces, not capabilities.
        If a simplification alone would drop a working path (e.g. manual entry absent from a catalog),
        fix the proposal to keep it. Ask only when the goal itself forces a trade-off.
        Settle engineering alternatives by evidence. For a remaining user choice, compare the concrete
        outcomes and worst-case costs; finish the recommended branch when possible before asking.
        Reuse the solver's cases in edits, Task Script, dependencies and acceptance. Account for affected
        paths by change, existing coverage or a concrete distinction`(issue, proposal)
    val subject = `Pin the exact proposed text, base revision, premises and evidence for review`(issue, draft)
    // Seats belong to this card's design review across revisions. Only conclusions depend on version and premises.
    val prior = `Recover seats and receipts from the original card, bound root and designer history by board, filename and objective`(issue)

    // Only obvious deletions, reuse or local corrections. A short diff or reuse alone proves nothing.
    val review = if (prior.settles(subject)) prior else {
        val local = !prior.hasAnySeat && !`Open design, state/lifetime change, concurrency, protocol, cross-module coordination or uncertainty`(subject)
        if (local && `Prove from failing and working cases that one existing rule suffices and preserves all other effects`(subject)) {
            `Return a local proof bound to this text, premises and before/after evidence`(subject)
        } else {
            // Two independent read-only children. Neither designer, solver nor investigator counts. No peer hints.
            // Effects seat: try to break the rule through a different reachable path, cancellation, retry or missed delivery.
            // Simplicity seat: challenge both repeated local fixes and needless unification of independent lifetimes.
            // What counterexample requires this representation, not just the behavior it implements?
            // Astra adjudicates against primary evidence. Correct only the proposed text; the original pair rechecks affected claims.
            crossCheck(subject, prior)
        }
    }

    // Consume the returned revision, not the pre-review draft. Execution dependencies gate Active only.
    val reviewed = `Take the final reviewed text and premises only with a local proof or both seat IDs,
        matching receipts and resolved findings`(review)
        ?: return `Return the latest draft, receipts, gap and next step without an action`(review)
    // Depth of review does not determine who decides. Reassess the settled text, not a solver's flag.
    val choice = `What would the user have to give up or newly accept that their decisions do not settle?
        Name the affected consumer and consequence: lost capability, incompatible promise, material cost,
        irreversible risk or an explicitly reserved change (including frozen semantics).
        Correct conflicts with known requirements instead of offering them again. No hypothetical vetoes.
        Missing technical facts are gaps, not choices. History guides design, never grants permission`(issue, reviewed)
    if (reviewed.hasTechnicalBlockers || choice.needsEvidence || (!reviewed.readyForPlanning && !choice.requiresUser))
        return `Return the planning gap and next step without an action`(reviewed)
    val askRoute = choice.requiresUser || (issue.phase == Phase.Discussion && !issue.routeConfirmedByMandateOrReply(reviewed))
    // A pending choice may block the move without preventing review of a complete recommended option.
    val complete = `This exact option has a complete plan and no planning blocker beyond the decision itself`(reviewed)
    if (!askRoute && !complete) return `Return the planning gap and next step without an action`(reviewed)
    val direct = complete && !askRoute && !issue.enqueueOnHold && `Apply only the explicit board grant to
        this whole version. For simple, safe, bloat-free work show the single rule, preserved obligations,
        bounded effects and why additions are necessary. A shared derivation replacing copies can qualify
        even across public APIs or modules. Neither line count nor reviewer count decides.
        Exclude contrary instructions, required individual approval and unapproved frozen changes`(issue, reviewed)
    // Route alone is not enqueue approval. Recheck independent authority after a reply or revision.
    return `Return final text, receipts, route, holds and authority with its source, version and reason.
        No question when covered. Otherwise ask only for the missing decision or permission, naming
        the concrete consequence. For a complete reviewed option offer route plus explicit enqueue in
        one answer, not two prompts. Distinguish route only, revision and deferral. Never ask for held
        or already granted approval`(issue, reviewed, choice, askRoute, complete, direct)
}

// A stopped turn, pending question, revision, evidence wait or failed move is not a finished review.
private fun archiveOwnReview(issue: Task) {
    `Verify I am the dedicated bound review root, not the scheduler; no outstanding work or unanswered decision`(issue)
    `Require recorded final closure or confirmed authorized enqueue (including Active or Done); finish reference repairs and release locks`(issue)
    syncBoardChanges(issue) // Leave any later Worker move to its owner.
    // Archive the Session, never delete it or advance the card further. On recovery retry only missing cleanup.
    sh("kodex session archive --agent \"\$KODEX_AGENT_ID\"")
    `Verify my root ID and archived lifecycle from receipt or agent status; report unresolved failure`()
}

// macOS, designated Planner only. On this watcher's READY exit or a recovery wake, re-enter
// advanceDiscussions(board, watch = true) in the same session. Ignore unrelated terminal exits.
private suspend fun armDiscussionWatcher(board: Path) {
    val root = board.toAbsolutePath().normalize()
    val cmd = "exec uv run --no-project python -B -u ~/.agents/skills/kanban-planner/watch_discussion.py ."
    do {
        val terminal = `Reuse running terminal by owner, environment, cwd and command via kodex terminal list`(root, cmd)
            ?: spawn_terminal(cmd, workdir = root, timeout = 2, notify_on_exit = true,
                name = "Planner: Discussion 新卡；退出时重读 kanban-planner，先续监听再按原授权推进")
        // Inspect initial output or kodex terminal read. Resolve unknown starts by ref, never spawn twice.
        val state = `Check terminal lifecycle and ARMED / READY`(terminal)
        if (state.failed) return `Report once; still scan this pass and defer rearming to recovery`(terminal)
    } while (state.ready) // An arrival during startup consumed the one-shot watch. Rearm before scanning.
    // While awaiting other work include terminal.exited_event_id in await_event with a positive timeout.
    // Otherwise notify_on_exit wakes this session. On explicit stop release only our watcher; do not rearm.
}
```
