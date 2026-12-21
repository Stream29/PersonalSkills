---
name: kanban-planner
description: Turn kanban problems into proposals. Advance the Discussion queue once or watch for arrivals; hand each proposal to its own review session.
---

# Kanban Planner

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../../skills/better-code-abstract/SKILL.md")
@file:Import("../ask-user/SKILL.md")
@file:Import("../../skills/agent-preference/SKILL.md")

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
    if (!issue.`save if current and hand off only for Planning or a necessary user decision`(proposal)) return
    // One command: under flock verify revision, reuse or spawnSession(), record the binding,
    // unlock, then submit reviewIssue once. Resolve uncertain receipts before resending.
    val session = `Bind or reuse the review session and deliver reviewIssue`(issue)
    `Report the session link or delivery failure`(session, issue)
}

fun solve(issue: Task): Proposal {
    val goal = `Separate the required outcome and constraints from the suggested fix`(issue)
    val cases = `Trace the failure and its closest working counterpart to the outcome each consumer needs`(issue)
    if (cases.alreadyCover(goal)) return `Show what covers the need and what remains unexplained`(cases)

    val model = cases.relevantCode?.let(::understandCodeModel)
    // Solve desired = f(observed) before changing the inputs. Try deletion before replacement.
    val rule = `Derive the simplest rule at the point of use, treating internal assertions as hypotheses`(goal, model, cases)
    // Identical observations needing different actions, a missing capability or a cost bound can force a wider change.
    if (rule.fallsShort) `Use the counterexample to revise the model or adapt a peer's mechanism whose premises hold here`(rule, cases)

    // Derive recovery from the retry's actual return value. No new write does not imply prior delivery.
    for (gap in rule.interruptibleHandoffs) {
        val replay = `Stop after the effect but before notification. Follow the next attempt through acknowledgement`(gap)
        `Correct the rule to recover any missed delivery without repeating the effect. Reconcile unknown outcomes`(rule, replay)
    }
    if (rule.needsEvidence) return `Keep what holds and identify the observation that would change the choice`(rule)
    if (rule.needsUser) return `Give the common solution and recommendation. Compare worst-case totals including the first attempt; ask only for the trade-off`(rule)
    return `Lead with the rule and necessary edits. Show what each consumer sees, including how a missed delivery is recovered`(rule, cases)
}

// Only the bound Session moves the card. Recheck ownership and revision under flock on writes, never while waiting.
suspend fun reviewIssue(issue: Task) {
    var proposal = issue.savedProposal
    while (issue.phase in setOf(Phase.Discussion, Phase.Planning) && (proposal.readyForPlanning || proposal.needsUser)) {
        val ready = !proposal.needsUser && proposal.readyForPlanning &&
            (issue.phase == Phase.Planning || issue.routeConfirmedByMandateOrReply(proposal))
        if (ready) `Enter or update Planning on this card with the solution, Task Script, dependencies and acceptance`(issue, proposal)
        val reply = askUser(if (ready) `Discuss this revision or explicitly approve it for Executable`(proposal)
                            else `Explain the alternatives and ask for the missing decision`(proposal))
        issue.recordFeedback(proposal, reply)
        if (reply.defersOrDeclines) return
        if (ready && issue.phase == Phase.Planning && reply.approvesExecutableForThisCompleteRevision(issue, proposal))
            return planAndEnqueue(issue)
        proposal = `Revise in this Session and save; retain the binding across evidence waits`(issue) { solve(issue) }
    }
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
