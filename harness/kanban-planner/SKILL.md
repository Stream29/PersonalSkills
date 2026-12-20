---
name: kanban-planner
description: Turn a kanban problem into a concrete solution. Design or revise one proposal, or advance existing Discussion issues.
---

# Kanban Planner

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../../skills/better-code-abstract/SKILL.md")
@file:Import("../ask-user/SKILL.md")
@file:Import("../../skills/agent-preference/SKILL.md")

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

// External hourly pass (end to end unverified). Resume by board + filename and receipts; skip owners, deferrals and unchanged waits.
suspend fun advanceDiscussions(board: Path) = supervisorScope {
    for (issue in `Claim eligible Discussion problems within the board mandate`(board)) launch {
        val proposal = issue.pendingHandoff ?: `Resume or delegate one read-only subagent per issue`(issue) { solve(issue) }
        if (!issue.`save if current and hand off only for Planning or a necessary user decision`(proposal)) return@launch
        val session = `Bind or reuse Session under flock, release flock, and deliver reviewIssue once in one command`(issue)
        // Single shell command: under flock verify revision, reuse or spawnSession(), write binding, release flock, then submit reviewIssue once.
        // Never hold flock across turns or leave a spawned Session empty across turns.
        `Report the Session link or delivery failure`(session, issue)
    }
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
```
