# Kanban Planner

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// One pass by default. In watch mode arm before scanning, then leave the watcher armed between turns.
actual suspend fun advanceDiscussions(board: Path, watch: Boolean) = supervisorScope {
    if (`Planner paused by its owner`(board)) return@supervisorScope `Release only our listener; preserve handoffs`(board)
    if (watch) armDiscussionWatcher(board)
    val batch = `Claim eligible Discussion cards within the current mandate. Resume only our own unfinished
        moves and handoffs by receipt, even after reaching Planning; never sweep the Planning queue. Revisit dependencies when
        their source gains a result, changes owner or plan, withdraws it or delivers, even if this card is untouched`(board)
    `Before dispatch, share related evidence and existing plan revisions by the rule they affect.
        Assign known common work once: prefer its current owner, otherwise one eligible stable filename.
        Give peers their distinct cases to check. A shared file or topic alone proves no overlap`(batch)
    for (issue in batch) {
        launch { planIssue(issue) }
    }
}

// Reconcile by board + stable filename, revision and receipts. Skip empty cards, templates,
// other owners, deferrals and unchanged waits. Never wait for a user's reply in the queue session.
private suspend fun planIssue(issue: Task) {
    // A delivered first message counts even before the recipient records its binding.
    if (`Bound, delivered, conflicting owner or uncertain creation`(issue))
        return `Reconcile original receipts only; never take back the card or create a replacement`(issue)
    val step = `Resume a reserved handoff without reapplying the plan`(issue)
        ?: issue.applyPlan(`Recover our matching planRevision result or unfinished move`(issue) ?: designIssue(issue))
    syncBoardChanges(issue)
    if (step.enqueued) return `Verify the authorized move by filename and receipt, including later phases`(issue)
    if (step.blocked || !step.complete || step.questions.isEmpty()) return

    // No technical work remains. Only the user's decision blocks the settled plan.
    val delivery = issue.withCurrentDraft {
        `Require the same outstanding decision and sole claimant. Reserve once on the original card;
            freeze scheduler moves. Return the saved post-reservation version and any existing empty root.
            Stop on competing dispatch or unknown creation. Only confirmed noncreation permits spawn`(issue, step)
    }
    val work = `Prepare fixed user dialogue in the board workspace: read ~/.agents/skills/kanban-workflow/planner.md
        and run reviewIssue on this stable filename and saved version. Include the complete settled plan,
        evidence, receipts, exact question, recommendation, consequences, prepared actions, grants and overrides with sources, lock path
        and original designer contact. Present it on arrival with a durable ask (never prescribe --wait);
        do not commission another design or review.
        Stop at enqueue; self-archive only after confirmed enqueue or explicit final closure`(delivery, step)
    require(work.isFixedDialogue())
    val session = delivery.originalRoot ?: spawnSession(targetEnv = issue.environment, work = work)
    `Verify root, workspace, model, author and unique first message. Only on confirmed nondelivery
        send it once to that same empty root. Report the link or unresolved handoff`(session, work.message)
}

// One read-only Astra owner per card. Only planRevision calls crossCheck for this design;
// do not preassign reviewers or add a review around solve or the returned plan.
// Send grants, sources, overrides and shared evidence up front. Reconcile parent, assignment and result before dispatch.
private suspend fun designIssue(issue: Task): Proposal {
    val result = issue.matchingSolveResult ?: issue.confirmedCoverageWithoutNewEvidence
        ?: issue.`If all work awaits another card's unsaved result and there is no independent case,
            new evidence or decision here, return a dependency on its stable filename, otherwise null`()
        ?: `Resume or assign the solver via kodex agent spawn. Follow the invariant beyond the reported path;
            reuse common work and solve only uncovered cases`(astra, issue) { solve(issue) }
    val proposal = `Reconcile by effect against current revisions, using the same owner order for late matches.
        Record pending dependencies on this card without a second plan or review. Link proven coverage
        and keep independent gaps. Never count a plan as delivery or transfer ownership or approval`(issue, result)
    if (proposal.fullyCovered || proposal.onlyDependency) return proposal.withoutAction()
    return `Continue the same Astra solver with the reconciled proposal. Reuse prior design work and
        review seats; await the final result, not submission. Never replace an unconfirmed assignment`(proposal) {
        planRevision(issue, proposal)
    }
}

// One move path. Before handoff only the mandated Planner writes; after handoff only the bound root writes.
// A design receipt is not authority. No Worker, implementation or automatic Git grant.
private fun Task.applyPlan(revision: Proposal) = withCurrentDraft {
    val step = `Require the mandated unbound Planner with no reserved handoff or the bound dialogue root.
        Check base revision, author, inputs and current authority. Save changed text, designer ID,
        fast-path or review receipts and prepared actions on the original card. Consume each input once.
        Persist any unfinished move or handoff before changing phase; resume only missing effects`(this, revision)
    if (step.blocked || !step.complete || step.noAction) return@withCurrentDraft step.withoutAction()
    `Require the original Astra designer's result for this exact text, scope and premises. Accept only
        its explicit fast-path receipt or both settled review receipts for that version. Never reclassify here`(this, step)
    if (step.routeConfirmed) {
        `Enter or resume Planning unchanged under the recorded route grant. Preserve separate holds`(this, step)
        if (step.enqueueOnHold) return@withCurrentDraft step.withoutAction()
        if (step.hasEnqueueAuthority) {
            `Recheck sole writer, Planning, exact settled version and project admission gates. Stop on new
                input, a hold, unresolved decision or planning blocker. Where project policy requires a
                separate release, verify the consumer will respect it before enqueue. Require explicit
                approval of this version or the designer's direct-entry proof under the current board grant.
                Record source, version and reason or stop`(this, step)
            moveTo(Phase.Executable)
            return@withCurrentDraft `Record the move receipt; finish reference repairs`(this, step)
        }
    }
    `Return only the outstanding user decision: route in Discussion or approval in Planning.
        Save the current question and actions against the resulting version`(this, step)
}

// Fixed dialogue root: read applyPlan, withCurrentDraft and archiveOwnReview, not the solver or watcher.
// Neon primary; DeepSeek Flash Max fallback. Present settled options, relay feedback
// and apply receipts. No investigation, technical approval or design dispatch on arrival.
// Keep existing bindings, including older in-flight reviews.
actual suspend fun reviewIssue(issue: Task) {
    while (true) try {
        // Filter by commit_type (IndexEvent.Steer for inputs; AssistantMessage.Final for cited receipts)
        // or targeted kodex agent sql; never dump unfiltered commit groups or swallow query errors.
        // Locate via metadata; read full text whenever comparing content, hashes or writing back.
        val events = `Batch checks for this root and card only: first delivery, owner, designer, ask and move
            receipts. Read ordered IndexEvent.Steer inputs (UserMessage, AskUserAnswered, user_note and
            unconsumed recorded inputs) and exact cited receipts by agent, commit/part index, author and version`(issue)
        // Wait for the scheduler's short flock. In a Git checkout use .git/kanban-locks/<filename without .md>.lock
        // for exclusion only. Never write state into the lock, replace it or search other cards for a template.
        val current = issue.withFlock {
            `Locate the stable filename in the five phases. Require a unique card and my binding across revisions.
                On first claim require the exact handoff version and unique matching first receipt; write my root ID,
                handoff version and solver receipt on the original card and read it back. Bind the saved
                plan to that metadata-only change. Stop on conflict.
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
            current.hasMatchingDesignResult ->
                issue.applyPlan(`Consume the original designer's settled result or gap for the latest inputs`(current))
            current.hasUnsentUserRevision -> {
                `Forward only the missing feedback, snapshot and grants to the recorded Astra designer
                    via kodex agent submit. Request planRevision on the revised scope; reuse any original
                    seats for affected claims. Have the designer submit its result back to this root
                    if outside its child tree. Include user choices requiring a different design.
                    Recover by input IDs before sending; never replace a missing receipt with another agent`(current)
                return
            }
            current.designOutstanding ->
                return `Resume collection by assignment receipt. If delivery failed, recover only the
                    missing result from the same designer; do not restart review or ask from stale text`(current)
            current.hasNewAnswer || current.hasUnfinishedMove ->
                issue.applyPlan(`Match an exact prepared action. Notes and ambiguity are not approval.
                    Confirming the route alone grants no enqueue authority`(current))
            current.unchangedPendingQuestion || current.pausedAfterPlanning -> return
            else -> `Load only the remaining decision from the current complete settled version and
                applied receipts. After route confirmation only missing approval can remain`(current)
        }
        if (step.enqueued) {
            if (!`Confirm authorized move by stable filename and receipt, including later phases`(issue)) return syncBoardChanges(issue)
            return archiveOwnReview(issue)
        }
        syncBoardChanges(issue)
        if (step.blocked || !step.complete || step.questions.isEmpty()) return
        issue.withCurrentDraft { `Require this version still lacks the named decision or authority before presenting`(issue, step) }
        // Create durably (no `--wait` in Kodex CLI) so the ask and ask_id survive disconnects.
        // On a lost receipt or CLI disconnect, check `kodex ask get <ASK-ID>`, `kodex ask list --agent <own root>` and Steer answers first.
        val ask = `Recover by purpose, revision and ask ID. Reuse a pending route question if its choices
            and consequences are unchanged; stop if an ask outcome stays unknown. Re-ask once durably for the
            same settled version only when an identified ask is confirmed withdrawn (ASK_UNAVAILABLE and absent
            from ask list with no Steer answer; never on lookup failure), noting its ID; never transfer approval
            to a changed plan. If replacing an obsolete ask, withdraw it where supported or identify its ID as
            obsolete in the replacement. Never answer for the user. Only for a missing decision, show Astra's
            recommendation, ask once and retain the ID and revision`(step) {
            askUser(step.questions)
        }
        if (!ask.answered) return // Resume on reply; no second wait or duplicate question.
        // An immediate answer takes the same recovery path as a later message.
    } catch (_: ReviewOutdated) {
        `Invalidate stale actions. Keep the binding; report changed premises to the original planning owner
            for revalidation, never transfer approval or ask the user to repair a technical gap`(issue)
        return
    }
}

private fun solve(issue: Task): Proposal {
    val goal = `Separate the required outcome and constraints from the suggested fix`(issue)
    val paths = `Trace the failure and its closest working counterpart. What must remain true for whom,
        at what point? Follow that fact to its owner and the real paths that establish, invalidate or rely on it`(issue, goal)
    // Solver loads ~/.agents/skills/development-conventions/better-code-abstract.md for understandCodeModel.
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
// Designer and review seats load ~/.agents/skills/development-conventions/better-code-abstract.md when modeling or auditing representation.
private suspend fun planRevision(issue: Task, priorDraft: Proposal): Proposal {
    val proposal = `Use the latest draft and all outstanding messages, notes, choices and edits. Reuse valid
        work; apply solve to missing or changed premises, including a legacy draft scoped only to the symptom.
        Return incorporated input IDs. Never infer approval from feedback`(issue, priorDraft)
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
        outcomes and worst-case costs. Finish the recommended option before handoff; only complete
        alternatives settled by planRevision may carry prepared approval actions.
        Reuse the solver's cases in edits, Task Script, dependencies and acceptance. Account for affected
        paths by change, existing coverage or a concrete distinction`(issue, proposal)
    `Derive task and subtask scopes from each proposed plan. Make context, effects, resources
        and outcomes precise enough to dispatch without repeating the investigation`(draft)
    val subject = `Pin the exact text, task and subtask scopes, base revision, premises and evidence`(issue, draft)
    // Seats belong to this card's design review across revisions. Only conclusions depend on version and premises.
    val prior = `Recover seats, pending assignments and receipts by board, filename and objective
        from the card, designer and any existing handoff`(issue)

    // Judge Astra's complete solution on every revision, before assigning reviewers. A broad request
    // can reduce to one local rule; a small request can expand. File and line counts do not decide.
    // Two views reusing one elapsed label can qualify; a one-file change to concurrent admission cannot.
    val fast = `Confirmed no prior seat or pending assignment, and no required independent review`(issue, prior) &&
        `The plan covers the entire goal without dropping or deferring work. Evidence establishes
            all four for the task and its subtasks together:
            Context: the owning rule and its direct uses suffice to explain every affected case.
                No open design question, material uncertainty or trade-off.
            Effects: one low-risk local change at one owner. Other edits only wire in or test that
                same rule. No change to contracts, protocols, state, lifetimes or concurrency.
            Resources: no coordination across modules, other work or shared resources is needed.
            Outcome: one focused check can show the intended result and what must stay unchanged,
                using concrete inputs and expected outputs or an equivalent direct observation,
                without relying on event ordering or interleavings`(issue, subject)
    val plan = if (fast) {
        // No separate proof, reviewer or challenge round.
        `Use Astra's draft unchanged. Return a fast-path receipt for Task State bound to the pinned subject,
            citing the local effect and acceptance check already in the plan`(draft, subject)
    } else {
        // Two independent read-only children, not the designer or investigator. No peer hints.
        // Effects: challenge alternate paths, cancellation, retry and missed delivery.
        // Simplicity: challenge repeated fixes and needless unification of independent lifetimes.
        // What counterexample requires this representation, not just the behavior it implements?
        // Astra adjudicates against primary evidence. Revise only the proposal; the same pair
        // challenges findings and rechecks affected claims until settled.
        val review = if (`Both original seats settled this exact subject`(prior, subject)) prior
            else crossCheck(subject, prior)
        `Use the returned final plan and premises, not the starting draft. Require both seat IDs,
            matching receipts and resolved findings`(review)
            ?: return `Return the latest draft, receipts, gap and next step without an action`(review)
    }
    // Both paths have the same decision and authorization gates. Execution dependencies gate Active only.
    val choice = `What would the user have to give up or newly accept that their decisions do not settle?
        Name the affected consumer and consequence: lost capability, incompatible promise, material cost,
        irreversible risk or an explicitly reserved change (including frozen semantics).
        Correct conflicts with known requirements instead of offering them again. No hypothetical vetoes.
        Missing technical facts are gaps, not choices. History guides design, never grants permission`(issue, plan)
    if (plan.hasTechnicalBlockers || choice.needsEvidence || (!plan.readyForPlanning && !choice.requiresUser))
        return `Return the planning gap and next step without an action`(plan)
    val askRoute = choice.requiresUser || (issue.phase == Phase.Discussion && !issue.routeConfirmedByMandateOrReply(plan))
    // A pending choice can block the move without preventing a complete recommended option.
    val complete = `This exact option has a complete plan and no planning blocker beyond the decision itself`(plan)
    if (!complete) return `Return the planning gap and next step without an action`(plan)
    val direct = !askRoute && !issue.enqueueOnHold && `Apply only the explicit board grant to
        this whole version. For simple, safe, bloat-free work show the single rule, preserved obligations,
        bounded effects and why additions are necessary. A shared derivation replacing copies can qualify
        even across public APIs or modules. Neither line count nor reviewer count decides.
        Exclude contrary instructions, required individual approval and unapproved frozen changes`(issue, plan)
    // Route alone is not enqueue approval. Recheck independent authority after a reply or revision.
    return `Return final text, receipts, route, holds and authority with its source, version and reason.
        No question when covered. Otherwise ask only for the missing decision or permission, naming
        the concrete consequence. For a complete settled option offer route plus explicit enqueue in
        one answer, not two prompts. Distinguish route only, revision and deferral. Never ask for held
        or already granted approval`(issue, plan, choice, askRoute, complete, direct)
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

// Designated Planner only. On this watcher's READY exit or a recovery wake, re-enter
// advanceDiscussions(board, watch = true) in the same session. Ignore unrelated terminal exits.
private suspend fun armDiscussionWatcher(board: Path) {
    // Native notifications on macOS, Linux and Windows (Windows not yet tested on a live host).
    // Python standard library only. Expand the path on the executing host.
    val root = board.toAbsolutePath().normalize()
    val script = "~/.agents/skills/kanban-workflow/scripts/watch_discussion.py"
    val cmd = `Run uv run --no-project python -B -u SCRIPT . with the expanded script path quoted for
        the target shell. Prefix exec only on POSIX shells. Keep the watcher in the foreground`(script)
    do {
        val terminal = `Reuse the running terminal by owner, environment, cwd, command and launch receipt
            via kodex terminal list. Keep a verified ARMED listener through a script move until it exits.
            Only confirmed absence allows a new start`(root, cmd)
            ?: spawn_terminal(cmd, workdir = root, timeout = 2, notify_on_exit = true,
                name = "Planner: Discussion 新卡；退出时重读 kanban-workflow/planner.md，先续监听再按原授权推进")
        // Inspect initial output or kodex terminal read. Resolve unknown starts by ref, never spawn twice.
        val state = `Check terminal lifecycle and ARMED / READY`(terminal)
        if (state.failed) return `Report once; still scan this pass and defer rearming to recovery`(terminal)
    } while (state.ready) // An arrival during startup consumed the one-shot watch. Rearm before scanning.
    // While awaiting other work include terminal.exited_event_id in await_event with a positive timeout.
    // Otherwise notify_on_exit wakes this session. On explicit stop release only our watcher; do not rearm.
}
```
