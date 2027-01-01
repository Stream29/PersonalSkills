# Kanban Planner

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("review.md") // Shared applyPlan/withCurrentDraft; fixed dialogue reviewIssue lives here.
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Direct Planning: this root owns one assignment, not the queue or a separate review session.
// Commissioned full Planning (direct or queued) covers standard plan review and seeking the missing
// approval, not granting it or starting implementation.
// Research only, card creation only, a draft or a requested preview ends at that deliverable instead.
actual suspend fun planAndEnqueue(task: Task) {
    while (true) try {
        val current = `Reconcile this card by board and stable filename. Read the original goal, latest limits,
            and ordered original messages, notes, retractions or objections, approvals, design and move receipts;
            associate each once with this root, card, question and version. Reuse consumed facts on normal
            iterations; process only new inputs and unfinished effects. Verify any original pending ask by
            this root, card, purpose, revision, choices, consequences and ask ID. Later objections suspend approval.
            Distinguish pausing the whole task from holding only enqueue; carry that hold through design and applyPlan`(task)
        if (current.confirmedEnqueue) return `Use the confirmed enqueue receipt; finish only our pending handoff`(task)
        if (current.moveUncertain || current.phase !in setOf(Phase.Discussion, Phase.Planning))
            return `Report the original receipt or uncertainty without replaying the move`(task)
        // Only an unchanged wake can sleep: no new input, result, unfinished move or independent work.
        // Guards apply only to the question currently needed; never skip new inputs, valid answers or an
        // explicit pause. Only a confirmed withdrawn ask with no answer proceeds to askPlanDecision recovery.
        if (current.unchangedPendingQuestion) return
        if (current.askOutcomeUnknown) return `Report the missing receipt; recover the original ask, never resend`(task)
        task.withCurrentDraft {
            `Require this root as sole planning owner, with no reserved or bound handoff. Preserve decisions,
                refusals and limits in Task State. Stop on competing or uncertain ownership`(task, current)
        }
        // Only pausing or declining the whole task short-circuits; holding only enqueue still refines and settles affected plan reviews through the original owner.
        if (current.wholeTaskPausedOrDeclined || current.requestedOutcomeDelivered) return syncBoardChanges(task)

        // A reply or a review receipt is an input, not the end of Planning.
        val proposal = `Recover an exact planRevision result, unfinished move or prepared action for this reply.
            Route confirmation is not enqueue. On changed scope, premises or a technical gap, pass the delta
            to the original designer through designIssue instead; reuse valid evidence and seats`(task, current)
            ?: designIssue(task)
        if (`The requested draft needs no card change`(task, proposal))
            return `Deliver the draft`(proposal)
        val step = task.applyPlan(proposal)
        syncBoardChanges(task)
        if (step.enqueued) return
        if (`Requested endpoint reached, including an explicit stop before enqueue`(task, step)) return

        // Exhaust independent planning work before waiting. Never ask whether to keep planning.
        if (`A concrete next planning step is available: obtain evidence, refine change scope, split steps,
                settle delivery conditions and any requested acceptance steps or resolve a review finding.
                Carry the gap into designIssue; await assigned
                results by receipt. Require new input or a distinct next action, never repeat an unchanged gap.
                Put only requested implementation-stage checks in the execution plan, not the admission gate`(task, step)) continue
        if (step.technicalGap == null && !step.blocked && step.complete && step.questions.isNotEmpty()) {
            if (!task.askPlanDecision(step.questions)) return // Resume here on the original answer.
            continue
        }
        return `Report the verified external blocker, remaining work and exact resume trigger`(task, step)
    } catch (_: ReviewOutdated) {
        if (!`Fresh input or revision for the same owner and task, with no uncertain effects`(task))
            return `Report the conflict without writing or syncing`(task)
    }
}

// One pass by default. In watch mode arm before scanning, then leave the watcher armed between turns.
actual suspend fun advanceDiscussions(board: Path, watch: Boolean) = supervisorScope {
    if (`Planner paused by its owner`(board)) return@supervisorScope `Release only our listener; preserve handoffs`(board)
    if (watch) armDiscussionWatcher(board)
    val batch = `Claim eligible Discussion cards within the current mandate. Resume only our own unfinished
        moves and handoffs by receipt, even after reaching Planning; never sweep the Planning queue.
        Accept explicitly returned cards by stable filename and receipt only (never sweep Executable or
        Active), keeping any existing single-owner binding. Revisit dependencies when their source gains
        a result, changes owner or plan, withdraws it or delivers, even if this card is untouched`(board)
    `Before dispatch, share related evidence and existing plan revisions by the rule they affect.
        Assign known common work once: prefer its current owner, otherwise one eligible stable filename.
        Give peers their distinct uncovered issues. A shared file or topic alone proves no overlap`(batch)
    for (issue in batch) {
        launch {
            val returnedGap = `Explicit Worker return matching filename, version and receipt`(issue)
            if (returnedGap != null) {
                if (issue.phase == Phase.Executable) issue.withFlock {
                    if (`Unique card is still Executable, unstarted, safe return, matching sole writer and version, with no in-flight or unknown effects`(issue, returnedGap)) {
                        `Record new gap as planning input in Task State`(issue, returnedGap)
                        issue.moveTo(Phase.Planning)
                    }
                }
                if (issue.phase in setOf(Phase.Executable, Phase.Active))
                    return@launch `Keep block and original owner; for Active send only the new decision to the original planning owner and return the same-version receipt to Worker without redispatch`(issue, returnedGap)
            }
            planIssue(issue, returnedGap)
        }
    }
}

// Reconcile by board + stable filename, revision and receipts. Skip empty cards, templates,
// other owners, deferrals and unchanged waits. Never wait for a user's reply in the queue session.
private suspend fun planIssue(issue: Task, returnedGap: String? = null) {
    // Route an explicit return before old-binding checks; historical bindings and move receipts never
    // short-circuit it or reuse a pre-gap draft. Active work or unclear ownership stays with its owner.
    if (returnedGap == null && `Bound, delivered, conflicting owner or uncertain creation`(issue))
        return `Reconcile original receipts only; never take back the card or create a replacement`(issue)
    if (returnedGap != null && `An active binding or unclear ownership remains`(issue))
        return `Hand returnedGap only to the original owner without taking back the card`(issue, returnedGap)
    val step = if (returnedGap != null)
        issue.applyPlan(designIssue(issue)) // Reuse prior design and normal admission with the new gap input.
    else `Resume a reserved handoff without reapplying the plan`(issue)
        ?: issue.applyPlan(`Recover our matching planRevision result or unfinished move`(issue) ?: designIssue(issue))
    syncBoardChanges(issue)
    if (step.enqueued) return
    if (step.technicalGap != null)
        return `Outside lock, continue step.technicalGap with the original planning owner`(issue, step)
    if (step.blocked || !step.complete || step.questions.isEmpty()) return

    // No technical work remains. Only the user's decision blocks the settled plan.
    val delivery = issue.withCurrentDraft {
        `Require the same outstanding decision and sole claimant. Reserve once on the original card;
            freeze scheduler moves. Return the saved post-reservation version and any existing empty root.
            Stop on competing dispatch or unknown creation. Only confirmed noncreation permits spawn`(issue, step)
    }
    val work = `Prepare fixed user dialogue in the board workspace: read ~/.agents/skills/kanban-workflow/review.md
        and run reviewIssue on this stable filename and saved version. Include the complete settled plan,
        evidence, receipts, exact question, recommendation, consequences, prepared actions, grants and overrides with sources, lock path
        and original designer contact. Present it on arrival with a durable ask (never prescribe --wait);
        do not commission another design or review.
        End this review at enqueue; self-archive only after confirmed enqueue or explicit final closure`(delivery, step)
    require(work.isFixedDialogue())
    val session = if (delivery.originalRoot != null) {
        `Recover the reserved root. Require matching identity and delivery;
            send once only on confirmed empty-root nondelivery.
            Stop on uncertainty`(delivery, work)
    } else {
        spawnSession(targetEnv = issue.environment, work = work)
    }
    `Retain the confirmed handoff`(session)
}

// One read-only Astra owner per card. Only planRevision owns crossCheck for this design (not just deduplication after success);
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
        guarantee could reject and keep it out of the fix and promised outcome`(goal, model, cases)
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

// Astra designer only. Work on the supplied snapshot, never edit the board, ask the user or execute the plan.
// Reuse the queue's solve result and cited evidence. The designer checks technical drift and fills gaps,
// not the front desk. The investigator and the two independent review seats are distinct.
// Designer and review seats load ~/.agents/skills/development-conventions/better-code-abstract.md when modeling or auditing representation.
private suspend fun planRevision(issue: Task, priorDraft: Proposal): Proposal {
    val proposal = `Use the latest draft and all outstanding messages, notes, choices and edits. Reuse valid
        work; apply solve to missing or changed premises, including a legacy draft scoped only to the symptom.
        Return incorporated input IDs. Never infer approval from feedback`(issue, priorDraft)
    if (proposal.needsEvidence) {
        val facts = `Resume or assign read-only Astra for the blocking missing facts only;
            never run heavy/high-side-effect isolated verification, real-device or live-service E2E as needsEvidence. Await cited evidence`(astra, proposal)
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
        Reuse the solver's cases in edits, Task Script, dependencies, delivery conditions and any requested acceptance. Account for affected
        paths by change, existing coverage or a concrete distinction`(issue, proposal)
    `Keep the whole card's outcome. Use executionUnits to write small, independently deliverable steps
        into each proposed Task Script without adding a verification task per unit. Supply context, effects,
        resources, dependencies and the chosen approach. Settle design here, never in the executor`(draft, ::executionUnits)
    // Code changes include lightweight unit/invariant tests and lightweight E2E/startup smoke by default;
    // if existing E2E is too heavy, plan to make it lighter instead of dropping verification.
    // Heavy/high-side-effect isolation, real-device, live-service or production verification requires direct
    // human intent (not an inter-agent handoff, card draft or project gate).
    if (`Code change needs lightweight test/E2E or direct human intent includes heavy/external verification`(issue)) {
        `Settle the smallest effective plan (lighten heavy E2E rather than skipping it): claim, decisive observation,
            reusable evidence, environment, effects, resources, cleanup,
            cost, failure handling and stop conditions`(draft)
    } else if (`A project gate requires heavy/external verification without direct human intent`(issue)) {
        `Record the unmet gate and its boundary (e.g. before merge or release) without designing unrequested heavy verification or waiving the gate`(draft)
    }
    // Draft/preview/exploration-only mandates stop here; enqueueOnHold stays in full Planning and proceeds to plan review.
    if (`Only a draft, preview or exploration was requested;
            full Planning was not assigned`(issue))
        return `Return the requested draft without an action`(draft)
    // Review mandate comes from commissioned planAndEnqueue, authorized advanceDiscussions, or an explicit dual-seat request.
    val subject = `Pin the draft, scopes, premises, evidence and review mandate`(issue, draft)
    // Seats belong to this card's design review across revisions. Only conclusions depend on version and premises.
    val prior = `Recover seats, pending assignments and receipts by board, filename and objective
        from the card, designer and any existing handoff`(issue)

    // Judge Astra's complete solution on every revision. This selects review depth, not an executor.
    val fast = `No prior or pending seat and no required independent review`(issue, prior) &&
        hasSmallScope(subject)
    val plan = if (fast) {
        // No separate proof, reviewer or challenge round.
        `Return the draft and a fast-path receipt for its local effect
            and delivery condition`(draft, subject)
    } else {
        // Two independent read-only children, not the designer or investigator. No peer hints.
        // Effects: challenge alternate paths, cancellation, retry and missed delivery.
        // Simplicity: challenge repeated fixes and needless unification of independent lifetimes.
        // What counterexample requires this representation, not just the behavior it implements?
        // Astra adjudicates against primary evidence. Revise only the proposal; the same pair
        // challenges findings and rechecks affected claims until settled.
        val review = if (`Both original seats settled this exact subject`(prior, subject)) prior
            else crossCheck(subject, prior)
        `Extract the final plan and premises, not the starting draft. Require both seat IDs,
            matching receipts and resolved findings`(review)
            ?: return `Return the latest draft, receipts, gap and next step without an action`(review)
    }
    // Both paths have the same decision and authorization gates. Unresolved items block enqueue;
    // unfinished execution dependencies gate Active only.
    val choice = `Across this version and its subtasks, what technical facts, product choices or
        project-required explicit approvals (including frozen-contract changes) remain unsettled by
        existing decisions? Name the affected consumer and consequence: lost capability, incompatible
        promise, material cost, irreversible risk or an explicitly reserved change.
        Correct conflicts with known requirements instead of offering them again. No hypothetical vetoes.
        Missing technical facts are gaps, not choices. Reuse valid original approvals for this exact version; history alone grants nothing new`(issue, plan)
    if (plan.hasTechnicalBlockers || choice.needsEvidence || (!plan.readyForPlanning && !choice.requiresUser))
        return `Return the planning gap and next step without an action`(plan)
    val askRoute = choice.requiresUser || (issue.phase == Phase.Discussion && !issue.routeConfirmedByMandateOrReply(plan))
    // A pending choice can block the move without preventing a complete recommended option.
    val complete = `This exact option has a complete plan and no planning blocker beyond the decision itself`(plan)
    if (!complete) return `Return the planning gap and next step without an action`(plan)
    val direct = !askRoute && !issue.enqueueOnHold && `Apply only the explicit board grant to
        this whole version (direct never grants heavy/high-side-effect, real-device, live-service or production
        verification, or supplies an unsettled heavy verification plan). For simple, safe, bloat-free work show
        the single rule, preserved obligations, bounded effects and why additions are necessary. A shared derivation
        replacing copies can qualify even across public APIs or modules. Neither line count nor reviewer count decides.
        Exclude contrary instructions, required individual approval and unapproved frozen changes`(issue, plan)
    // Route or plain enqueue alone never covers missing special approvals. Recheck authority after a reply or revision.
    // Bundle only choices and special approvals intrinsic to the planned change with same-version enqueue (routine
    // lightweight unit/E2E checks are part of default code delivery).
    // Never bundle unrequested heavy/high-side-effect, real-device or live-service verification as mandatory for code
    // enqueue, or hide heavy verification scope and cost behind a generic enqueue label. When code enqueue also involves
    // optional or gate-linked heavy verification, keep one ask that separates baseline enqueue (noting any unmet gate
    // remains blocking) from explicit heavy verification.
    return `Return final text, receipts, route, holds and authority with its source, version and reason.
        Leave no question when every required decision, approval and enqueue basis is covered. Otherwise
        do not enqueue: ask once for the missing items on this complete settled option, naming each
        concrete consequence and bundling only intrinsic required choices or special approvals with explicit
        enqueue for the same version. Distinguish route only, revision and deferral. Never ask for held or
        already-granted approval, or pre-request Git or production grants outside the agreed delivery`(issue, plan, choice, askRoute, complete, direct)
}

// Designated Planner only. On this watcher's READY exit or a recovery wake, re-enter
// advanceDiscussions(board, watch = true) in the same session. Ignore unrelated terminal/script exits.
private suspend fun armDiscussionWatcher(board: Path) {
    // Native notifications on macOS, Linux and Windows (Windows not yet tested on a live host).
    // Python standard library only. Expand the path on the executing host.
    val root = board.toAbsolutePath().normalize()
    val script = "~/.agents/skills/kanban-workflow/scripts/watch_discussion.py"
    val cmd = `Run uv run --no-project python -B -u SCRIPT . with the expanded script path quoted for
        the target shell. Prefix exec only on POSIX shells. Keep the watcher in the foreground`(script)
    do {
        // Pick the launch tool strictly from this turn's declared schema (omit shell/interpreter to keep defaults):
        // legacy spawn_terminal(cmd = cmd, ...) -> terminal_id; new spawn_script(script = cmd, ...) -> run_id.
        // Pick read-only CLI lookup separately from the exact command column before TAB in `kodex tool list`
        // by matching the complete triplet (reject missing, corrupt, duplicate or mixed generations; never use
        // `kodex script list` to list runs):
        // legacy triplet `kodex terminal spawn` / `kodex terminal list` / `kodex terminal read` (`list` top-level array);
        // new triplet `kodex script spawn` / `kodex script runs` / `kodex script read` (`runs` strict ok:true `result.items`, `read` non-follow raw text).
        // Do not start if the launch tool is missing, conflicting, or disagrees with the confirmed CLI catalog.
        val watch = `Uniquely match any running watcher by owner, environment, cwd, command/script, launch receipt
            and ref via the confirmed read-only CLI catalog. Keep a verified alive ARMED listener across a script
            move or upgrade until it exits; do not replace it. Start only on confirmed absence of both in-flight
            starts and alive instances`(root, cmd)
            ?: `Launch once via the declared tool keeping default interpreter (omit shell/interpreter),
                workdir = root, timeout = 2, notify_on_exit = true,
                name = "Planner: Discussion 新卡；退出时重读 kanban-workflow/planner.md，先续监听再按原授权推进"`(root, cmd)
        // Inspect initial output or non-follow `kodex terminal read` / `kodex script read` (raw text).
        // On timeout, missing receipt or unknown start, resolve by the original ref first — never spawn twice.
        val state = `Check run lifecycle and ARMED / READY`(watch)
        if (state.failed) return `Report once; still scan this pass and defer rearming to recovery`(watch)
    } while (state.ready) // An arrival during startup consumed the one-shot watch. Rearm before scanning.
    // While awaiting other work include the original receipt's exact exited_event_id verbatim (do not rewrite
    // legacy keys) in await_event with a positive timeout.
    // Otherwise notify_on_exit wakes this session. On explicit stop release only our watcher; do not rearm.
}
```
