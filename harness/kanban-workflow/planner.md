# Kanban Planner

```kotlin
@file:Import("SKILL.md")
@file:Import("delivery.md")
@file:Import("review.md") // applyPlan, withCurrentDraft and askPlanDecision
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Full Planning includes review and seeking approval, not granting it or implementing.
// One task stays in this root. Stop at the requested endpoint, not the first reply.
actual suspend fun planAndEnqueue(task: Task) {
    while (true) try {
        val current = `Recover by board and filename. Bind ordered inputs, notes, retractions,
            grants and receipts once per root/card/question/version. Resume new inputs and open
            effects only. Objections suspend grants. An enqueue-only hold persists through
            applyPlan but does not pause design or review`(task)
        if (current.confirmedEnqueue) return `Finish only our pending handoff`(task)
        if (current.moveUncertain || current.phase !in setOf(Phase.Discussion, Phase.Planning))
            return `Report move receipt or uncertainty; never replay`(task)
        // Match only the needed ask per askPlanDecision. No sleep on new inputs, pause,
        // results, unfinished moves or independent work.
        if (current.unchangedPendingQuestion) return
        if (current.askOutcomeUnknown) return `Recover original ask or report gap; never resend`(task)
        task.withCurrentDraft {
            `Require sole owner and no reserved/bound handoff; save decisions, refusals and limits`(task, current)
        }
        if (current.wholeTaskPausedOrDeclined || current.requestedOutcomeDelivered) return syncBoardChanges(task)

        val plan = `Reuse matching planRevision, pending move or prepared action.
            Send changed scope, premises or gaps via designIssue`(task, current) ?: designIssue(task)
        if (`Draft only, no edits`(task, plan)) return `Deliver draft`(plan)
        val step = task.applyPlan(plan)
        syncBoardChanges(task)
        if (step.enqueued || `Requested endpoint reached`(task, step)) return
        // No permission prompt to continue. Implementation checks aren't admission gates.
        if (`Distinct work remains on evidence, scope, steps, delivery, acceptance or findings:
                return delta to original designer and await results`(task, step)) continue
        if (step.technicalGap != null || step.blocked || !step.complete || step.questions.isEmpty())
            return `Report verified blocker, remainder and resume trigger`(task, step)
        if (!task.askPlanDecision(step.questions)) return // resume on original answer
    } catch (_: ReviewOutdated) {
        if (!`Fresh input or revision for same owner/task with no uncertain effects`(task))
            return `Report conflict without writing or syncing`(task)
    }
}

// Queue: one pass by default. Never wait here for a human or sweep other phases.
actual suspend fun advanceDiscussions(board: Path, watch: Boolean) = supervisorScope {
    if (`Owner paused Planner`(board)) return@supervisorScope `Release our listener; preserve handoffs`(board)
    if (watch) armDiscussionWatcher(board)
    val batch = `Claim in-scope Discussion; skip empty cards, templates, deferrals, other owners
        and unchanged waits. Revisit dependency results, changes, withdrawals and delivery.
        Elsewhere resume only our receipts or explicit Worker returns`(board)
    `Share evidence first. Assign common effects once (owner, else one eligible filename),
        uncovered cases to peers. Shared files or topics alone don't prove overlap`(batch)
    for (issue in batch) launch {
        val gap = `Explicit Worker return by filename, version and receipt`(issue)
        if (gap != null && issue.phase == Phase.Executable) issue.withFlock {
            if (`Unique, still unstarted Executable, safe matching writer/version,
                    no live or unknown effects`(issue, gap)) {
                `Save gap in Task State`(issue, gap)
                issue.moveTo(Phase.Planning)
            }
        }
        if (gap != null && issue.phase in setOf(Phase.Executable, Phase.Active))
            return@launch `Keep block and owner. For Active route only returned decision to original
                planner, same-version receipt to Worker; no redispatch`(issue, gap)
        planIssue(issue, gap)
    }
}

private suspend fun planIssue(issue: Task, returnedGap: String? = null) {
    // Explicit returns precede historical bindings. Never reuse a pre-gap draft.
    val step = if (returnedGap != null) {
        if (`Active binding or unclear owner`(issue)) return `Relay gap only to original owner`(issue, returnedGap)
        issue.applyPlan(designIssue(issue))
    } else {
        if (`Bound, delivered, conflicting owner or uncertain creation`(issue))
            return `Reconcile original receipts only; never reclaim or replace`(issue)
        `Resume reservation without reapplying plan`(issue)
            ?: issue.applyPlan(`Recover matching planRevision or unfinished move`(issue) ?: designIssue(issue))
    }
    syncBoardChanges(issue)
    if (step.enqueued) return
    if (step.technicalGap != null) return `Continue gap outside lock with original planner`(issue, step)
    if (step.blocked || !step.complete || step.questions.isEmpty()) return

    // Only a human decision remains. Reservation freezes scheduler moves.
    val delivery = issue.withCurrentDraft {
        `Require unchanged decision and sole claimant. Reserve once on card; return version
            and any existing root. Spawn only on confirmed absence`(issue, step)
    }
    val work = `Board workspace: run reviewIssue(issue) per ~/.agents/skills/kanban-workflow/review.md.
        Supply filename/version, settled plan, evidence, receipts, question, recommendation, costs,
        consequences, actions, sourced grants/overrides, lock and designer. Present durable ask on
        arrival; stop at enqueue and self-archive per reviewIssue`(delivery, step)
    require(work.isFixedDialogue())
    val session = if (delivery.originalRoot == null) spawnSession(targetEnv = issue.environment, work = work)
        else `Match original root and delivery. Send once only on proven empty-root nondelivery`(delivery, work)
    `Retain confirmed handoff`(session)
}

// One read-only Astra solver per card. Send grants, sources, overrides and shared evidence up front.
// Reconcile parent, assignment and result before dispatch. Only planRevision owns design review.
private suspend fun designIssue(issue: Task): Proposal {
    val result = issue.matchingSolveResult ?: issue.confirmedCoverageWithoutNewEvidence
        ?: issue.`Return dependency by stable name if only waiting for another card's unsaved result`()
        ?: `Resume or spawn solver for uncovered cases`(astra, issue) { solve(issue) }
    val plan = `Reconcile effects against revisions in same owner order. Link coverage, record
        dependencies without duplicate reviews, keep gaps. Plans imply no delivery or transfer
        of ownership or approval`(issue, result)
    if (plan.fullyCovered || plan.onlyDependency) return plan.withoutAction()
    return `Continue same solver; await actual result, never replace uncertain assignment`(plan) {
        planRevision(issue, plan)
    }
}

// For code, solver and reviewers use ~/.agents/skills/development-conventions/better-code-abstract.md.
private fun solve(issue: Task): Proposal {
    val goal = `Separate required outcome and limits from proposed fix`(issue)
    val paths = `Compare failing and working paths. Who owns, establishes, invalidates or relies
        on the invariant, and when?`(issue, goal)
    val model = paths.relevantCode?.let(::understandCodeModel)
    val cases = `Vary identity, count, lifetime and endpoints. Interleave effects and receipts.
        Find shortest histories through recovery where identical views need different actions.
        Separate past effect, present truth and permission to retry. Vary one requirement to
        expose duplication`(goal, paths, model)
    if (cases.isNotEmpty() && cases.all { it.provenCoveredIncludingCost })
        return `Show coverage and unexplained observations`(cases)

    val rule = `Compare patch vs one owner rule. Derive, delete or reuse before adding state.
        Minimize total cost including future fixes. Verify claims. Extend effects or revocation
        only for a promise or explicit goal; else show valid actions lost`(goal, model, cases)
    if (rule.fallsShort) `Revise or adapt a peer rule; recheck cases and retain unresolved gaps`(rule, cases)
    for (gap in rule.interruptibleHandoffs)
        `Interrupt after effect before notification. Trace retry result through acknowledgement.
            Recover missed delivery without repeating effects; reconcile uncertainty`(rule, gap)
    `Group by invariant with histories and paths; split surviving failures; flag scope creep`(rule, cases)
    if (rule.needsEvidence) return `Name the decisive missing observation and what holds`(rule)
    if (rule.needsUser) return `Recommend a solution; compare worst-case totals including first attempt`(rule)
    return `Show rule, edits and consumer outcomes including recovery`(rule, cases)
}

// Designer resolves technical gaps on the snapshot. No board edits, asks or implementation.
// Unverified end to end: planning with default Neon and Astra pair.
private suspend fun planRevision(issue: Task, priorDraft: Proposal): Proposal {
    val plan = `Apply pending inputs and edits to latest draft; return IDs, not implied approval.
        Reuse valid work; solve changed or missing premises including symptom-only drafts`(issue, priorDraft)
    if (plan.needsEvidence) {
        val facts = `Resume or assign read-only Astra for blocking facts only; await sources.
            Never substitute heavy verification`(astra, plan)
        if (!facts.sufficient) return `Gap and next step, no action`(plan, facts)
        `Resolve affected premises`(plan, facts)
    }
    val draft = `Try direct values over wrappers, encodings or synthetic IDs. Preserve roles across
        interfaces. Derive each decision once. Trace callers, external uses and prior decisions
        through recovery. Migrate without loss (e.g. manual entry outside catalogs). Settle
        engineering by evidence. Compare concrete outcomes and worst costs for unavoidable
        trade-offs. Finish recommendation first; only settled options carry actions`(issue, plan)
    `Account for every affected path. Write executionUnits in Task Script with scope, dependencies,
        settled design, delivery and agreed acceptance. No per-unit test tasks`(draft, ::executionUnits)

    // AGENTS.md: default lightweight unit/invariant tests AND E2E/startup smoke; lighten, don't drop.
    // Heavy isolation, high-impact, device, live-service or production checks need direct human
    // intent, not a relay, draft or project gate.
    if (`Code needs routine checks or human requested special verification`(issue))
        `Plan just those checks: claim, decisive observation, reuse, environment, effects,
            resources, cleanup, cost, failure and stop conditions`(draft)
    if (`Project requires unrequested special verification`(issue))
        `Record unmet gate at its actual boundary without designing or waiving it`(draft)
    if (`Only draft, preview or exploration requested`(issue)) return `Draft without action`(draft)

    // Never preassign or wrap crossCheck. Only full Planning or explicit dual review mandates it.
    val subject = `Pin draft, scope, premises, evidence and review mandate`(issue, draft)
    val prior = `Recover seats and receipts by board, filename and objective across revisions
        from card, designer and handoff`(issue)
    val fast = `No prior or pending seat AND no required independent review`(issue, prior) && hasSmallScope(subject)
    val settled = if (fast) {
        `Draft and fast-path receipt for local effect and delivery condition`(draft, subject)
    } else {
        // Astra adjudicates on primary evidence. Exclude designer and investigator from seats.
        // Challenge alternate paths, cancellation, retry,
        // missed delivery, repeated fixes and forced lifetime sharing. What requires this representation?
        val review = if (`Both original seats settled this exact subject`(prior, subject)) prior
            else crossCheck(subject, prior)
        `Extract final plan and premises with both IDs, matching receipts and resolved findings`(review)
            ?: return `Latest draft, receipts, gap and next step; no action`(review)
    }

    // Same gates on both paths. Execution dependencies gate Active, not enqueue.
    val choice = `Check version and subtasks for missing facts, choices or approvals. Name consumer
        and actual loss, incompatibility, cost, irreversible risk or reserved change. Fix known
        conflicts. Recheck same-version authority after every reply or revision`(issue, settled)
    if (settled.hasTechnicalBlockers || choice.needsEvidence ||
        (!settled.readyForPlanning && !choice.requiresUser) ||
        `Option incomplete beyond the pending decision`(settled))
        return `Gap and next step, no action`(settled)
    val askRoute = choice.requiresUser ||
        (issue.phase == Phase.Discussion && !issue.routeConfirmedByMandateOrReply(settled))
    val direct = !askRoute && !issue.enqueueOnHold && `Explicit board grant covers whole version:
        one rule, preserved obligations, bounded effects, justified additions. Public or cross-module
        can qualify regardless of line or reviewer counts. No contrary instructions, individual approval
        requirements or unapproved frozen changes`(issue, settled)
    // No enqueue until settled. Neither route nor enqueue grants special checks. In one question
    // separate baseline enqueue from optional or gate-linked verification with scope and cost.
    // Unmet gates still block. Don't pre-request Git or production grants outside delivery.
    return `Return final text, receipts, route, holds and sourced grants with version and reason.
        Ask once only for missing, unheld decisions. Bundle only intrinsic choices or special approvals
        with explicit same-version enqueue; separate route, revision and deferral`(
        issue, settled, choice, askRoute, direct)
}

// Designated Planner only. Re-enter advanceDiscussions(board, true) here on READY exit or recovery,
// not unrelated exits. Native macOS/Linux/Windows notifications (Windows untested live).
private suspend fun armDiscussionWatcher(board: Path) {
    val root = board.toAbsolutePath().normalize()
    val script = "~/.agents/skills/kanban-workflow/scripts/watch_discussion.py"
    val cmd = `uv run --no-project python -B -u SCRIPT . in foreground; expand and quote on host,
        prefix exec on POSIX only`(script)
    // Match declared tool to complete command column before TAB in kodex tool list:
    // spawn_terminal(cmd) -> terminal_id; kodex terminal spawn/list/read (list: array).
    // spawn_script(script) -> run_id; kodex script spawn/runs/read (runs: ok:true result.items).
    // Never use script list for runs. Missing, corrupt, duplicate, mixed or conflicting: don't launch.
    do {
        val watch = `Match owner, environment, cwd, command, receipt and ref via read-only CLI.
            Keep live ARMED across upgrades or moves. Start only on proven absence including
            in-flight starts`(root, cmd)
            ?: `Launch once with default interpreter, workdir=root, timeout=2, notify_on_exit=true,
                name="Planner: Discussion 新卡；退出时重读 kanban-workflow/planner.md，先续监听再按原授权推进"`(root, cmd)
        val state = `Check lifecycle and ARMED/READY via initial output or non-follow raw read.
            Resolve uncertainty by original ref; never duplicate`(watch)
        if (state.failed) return `Report once, scan this pass, defer rearm to recovery`(watch)
    } while (state.ready) // one-shot consumed during startup; rearm before scanning
    // Include original exited_event_id verbatim in await_event with positive timeout during other
    // waits; otherwise rely on exit notification. On stop release only ours, don't rearm.
}
```
