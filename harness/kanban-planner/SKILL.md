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
    for (issue in `Claim eligible Discussion cards within the current mandate`(board)) {
        launch { prepareIssueReview(issue) }
    }
}

// Reconcile by board + stable filename, revision and receipts. Skip empty cards, templates,
// other owners, deferrals and unchanged waits. Never wait for a user's reply in the queue session.
private suspend fun prepareIssueReview(issue: Task) {
    val proposal = issue.pendingHandoff ?: `Resume or delegate one read-only subagent per issue`(issue) { solve(issue) }
    val handoff = issue.withFlock {
        issue.`save if current and hand off only for Planning or a necessary user decision`(proposal)
    }
    syncBoardChanges(issue)
    if (!handoff) return
    // New roots only. A change of model or revision never replaces a bound session.
    val work = `Prepare fixed user dialogue in the board workspace. First message: read kanban-planner
        (reviewIssue, withCurrentDraft, archiveOwnReview) and its needed imports (kanban-workflow,
        ask-user, agent-preference); do not load better-code-abstract in this root. Call reviewIssue
        on this board, stable filename and saved revision. Include proposal, evidence, grants and
        limits. Dispatch planRevision to Astra, present reviewed choices, apply recorded decisions
        and self-archive only on confirmed enqueue or explicit closure. Never implement`(issue, proposal)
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

// DeepSeek Flash Max is the bound dispatcher, not a designer, reviewer or Worker.
// Same entry on first delivery, reply, child completion and recovery. Only this root asks or writes the card.
// Load only reviewIssue's imports here (not better-code-abstract); keep receipt, hash and version checks local.
suspend fun reviewIssue(issue: Task) {
    // The root can start before spawn returns. Wait for the queue's short lock, not another message.
    issue.withFlock {
        `Verify unique card and existing ownership by my root ID across revisions. For a new claim require the exact
            handoff revision and unique matching receipt, then bind my root ID. Stop on conflict`(issue)
    }
    while (true) try {
        val events = `Recover child, ask and move receipts. Read UserMessage and AskUserAnswered in order,
            including user_note and recorded inputs whose actions have not finished`(issue)
        val current = issue.withFlock {
            `Reload the unique bound card. Preserve edits; associate each input once with its original question
                and revision. Later objections suspend approval. Keep refusals and holds until explicitly superseded:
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
            `Resume the original Astra designer by card and receipt, or assign once via kodex agent spawn.
                Send the snapshot and all outstanding feedback intact. Retain the child ID, submit only missing
                work and await the actual result. Reconcile uncertain delivery; never spawn a replacement`(astra, current) {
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
                    `Immediately recheck binding, Planning, completeness, no planning blocker or newer input.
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
        issue.withCurrentDraft { `Recheck the version and outstanding decision before presenting`(issue, step) }
        // Use the full ask ID or kodex ask list --agent <own root>. A lost receipt is not proof of absence.
        val ask = `Recover only this outstanding decision by revision, purpose and ask ID. Only if absent,
            show Astra's explanation and recommendation and ask once. Retain the ID and revision on creation`(step) {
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
    val cases = `Trace the failure and its closest working counterpart to the outcome each consumer needs`(issue)
    if (cases.alreadyCover(goal)) return `Show what covers the need and what remains unexplained`(cases)

    // Solver loads ~/.agents/skills/better-code-abstract/SKILL.md for understandCodeModel.
    val model = cases.relevantCode?.let(::understandCodeModel)
    // Solve desired = f(observed) before changing the inputs. Try deletion before replacement.
    val rule = `Derive the simplest rule at the point of use, treating internal assertions as hypotheses`(goal, model, cases)
    // Identical observations needing different actions, a missing capability or a cost bound can force a wider change.
    if (rule.fallsShort) `Use the counterexample to revise the model around the distinctions consumers need
        and who owns each decision, or adapt a peer's mechanism whose premises hold here`(rule, cases)

    // Derive recovery from the retry's actual return value. No new write does not imply prior delivery.
    for (gap in rule.interruptibleHandoffs) {
        val replay = `Stop after the effect but before notification. Follow the next attempt through acknowledgement`(gap)
        `Correct the rule to recover any missed delivery without repeating the effect. Reconcile unknown outcomes`(rule, replay)
    }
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
// Reuse the queue's solve result. The investigator and the two independent review seats are distinct.
// Designer and review seats load ~/.agents/skills/better-code-abstract/SKILL.md when modeling or auditing representation.
private suspend fun planRevision(issue: Task): Proposal {
    val proposal = `Use the latest draft and all outstanding messages, notes, choices and edits. Reuse unchanged
        work; solve only changed aspects. Return incorporated input IDs. Never infer approval from feedback`(issue)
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
        Equivalence requires unchanged contracts and constraints, with the same actions, observations and effects
        through recovery. Any public or frozen contract change is a real choice: show each option's affected
        interfaces and compatibility costs side by side for explicit approval.
        For a real choice, first compare feasible alternatives, shared design, recommendation and worst-case costs.
        Complete the design: edits, Task Script, dependencies and acceptance`(issue, proposal)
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
            // Neon: challenge consumer outcomes, failures, cancellation, retry and missed delivery.
            // Astra: remove a state or layer, split independent lifetimes or reuse a primitive.
            // What counterexample requires this representation, not just the behavior it implements?
            // Astra adjudicates against primary evidence. Correct only the proposed text; the original pair rechecks affected claims.
            crossCheck(subject, prior)
        }
    }

    // Consume the returned revision, not the pre-review draft. Execution dependencies gate Active only.
    val reviewed = `Take the final reviewed text and premises only with a local proof or both seat IDs,
        matching receipts and resolved findings`(review)
        ?: return `Return the latest draft, receipts, gap and next step without an action`(review)
    if (reviewed.hasTechnicalBlockers || (!reviewed.readyForPlanning && !reviewed.needsUser))
        return `Return the planning gap and next step without an action`(reviewed)
    val askRoute = reviewed.needsUser || (reviewed.readyForPlanning && issue.phase == Phase.Discussion &&
        !issue.routeConfirmedByMandateOrReply(reviewed))
    val complete = reviewed.readyForPlanning && reviewed.isFullyPlanned && !reviewed.hasBlockers
    if (!askRoute && !complete) return `Return the planning gap and next step without an action`(reviewed)
    val direct = !askRoute && !issue.enqueueOnHold && `Prove the whole plan simple, safe and bloat-free under an explicit board grant;
        no trade-off, frozen contract change or contrary instruction`(issue, reviewed)
    // Review is not authorization. A route choice alone never authorizes enqueue.
    return `Return final text, receipts, route status, holds and any direct-entry proof. Supply the explanation,
        recommendation and only the missing decision. Bind each option to its version and effect: send revisions
        back here, confirm a route with or without an enqueue hold, or explicitly approve enqueue. Combine route
        and approval only for a complete reviewed plan. Never request held or already granted approval`(issue, reviewed, askRoute, complete, direct)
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
