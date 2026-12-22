---
name: kanban-planner
description: Turn Discussion issues into plans. The bound session reviews the design before requesting a decision or enqueueing. Run once or watch for arrivals.
---

# Kanban Planner

```kotlin
@file:Import("../kanban-workflow/SKILL.md")
@file:Import("../../skills/better-code-abstract/SKILL.md")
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
    // Prepare the entire first message before creating anything. No root ID is needed in the prompt.
    val message = `reviewIssue: board, stable filename, saved revision, proposal, reviewDesign with read-only Neon and Astra children when required, grants, limits and self-archive`(issue)
    val session = issue.withFlock {
        `Recheck revision and ownership; reconcile binding, prior receipts and any interrupted creation by workspace and card`(issue)
            ?: `Create the dedicated review root with kodex session spawn --message in the same invocation, using agent-preference`(message)
    }
    // Spawn may create the root but fail at submit. Never spawn a replacement on timeout or missing receipt.
    `Verify the matching first message; only on confirmed non-delivery submit once to that same empty root`(session, message)
    `Report the confirmed session link or unresolved handoff`(session, issue)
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

// Use this guard for every bound write, including draft corrections during crossCheck. No waits or investigation under lock.
private fun <T> Task.withCurrentDraft(action: () -> T): T = withFlock {
    `Reload the unique card by board and stable filename; stop on conflicting binding, ownership or stage`(this)
    if (`Only phase links changed; verified same targets, design, premises and authorization scope`(this))
        `Rebind receipts to the equivalent revision`(this)
    else if (`Draft or premise differs from expected`(this)) throw ReviewOutdated()
    `Run action and track resulting revision`(action)
}

private suspend fun reviewDesign(issue: Task, proposal: Proposal): Proposal? {
    val draft = `Complete the design: edits, Task Script, dependencies and acceptance. For a real choice, first compare
        feasible alternatives, shared design, recommendation and worst-case costs`(issue, proposal)
    val subject = issue.withCurrentDraft { `Pin draft and evidence without rewriting unchanged content`(issue, draft) }
    // Seats belong to this card's design review across revisions. Only conclusions depend on version and premises.
    val prior = `Recover seats and receipts from the bound root and original card by board, filename and review objective`(issue)

    // Only obvious deletions, reuse or local corrections. A short diff or reuse alone proves nothing.
    if (!prior.settles(subject)) {
        val local = !prior.hasAnySeat && !`Open design, state/lifetime change, concurrency, protocol, cross-module coordination or uncertainty`(subject)
        if (local && `Prove from failing and working cases that one existing rule suffices and preserves all other effects`(subject)) {
            `Show before/after evidence and why no new mechanism is needed`(subject)
        } else {
            // Neither designer, solver nor discovery reviewers count. Same draft and evidence; no peer hints.
            // Neon: challenge consumer outcomes, failures, cancellation, retry and missed delivery.
            // Astra: remove a state or layer, split independent lifetimes or reuse a primitive. Which counterexample requires it?
            // Verify challenges against primary evidence, revise the draft and have the original pair recheck affected claims.
            crossCheck(subject, prior)
        }
    }

    // Returning from crossCheck is not a pass. Reuse receipts for unchanged claims, never for a changed design or premise.
    return issue.withCurrentDraft {
        `Even on recovery, reconcile the local proof or both reviewer IDs, receipts, resolved findings and reviewed version.
            Fill only missing records. Return the settled design; on missing review or evidence keep the gap and next step
            in this Session and return null without asking, enqueueing or archiving`(subject)
    }
}

// Only the dedicated bound root moves the card. Recheck ownership and revision under flock on writes, never while waiting.
suspend fun reviewIssue(issue: Task) {
    // A new root can start before spawn returns. Wait for the scheduler's short lock, not for another message.
    issue.withFlock {
        `Verify unique card and existing ownership by my root ID across revisions. Only for a new claim require the exact
            handoff revision and unique matching receipt. Stop on conflict`(issue)
    }
    if (`This review already concluded on the original card`(issue)) return archiveOwnReview(issue)
    while (issue.phase in setOf(Phase.Discussion, Phase.Planning)) try {
        // Normal reply, interrupted save and concurrent edits all resume here. The question pins the version, not the current path.
        val feedback = `Recover unprocessed decisions and edits across revisions from this root, including recorded but unapplied replies`(issue)
        val current = issue.withFlock {
            `Reload the unique bound card. Preserve concurrent edits; record each reply once against its original question and version.
                Respect closure, holds and refusals despite drift. Never transfer approval to a different plan`(issue, feedback)
        }
        if (`User definitively ended the review`(current)) return archiveOwnReview(issue)
        if (`Review declined or deferred without superseding instructions`(issue)) return syncBoardChanges(issue)
        var proposal = current.proposal
        if (current.hasUnappliedEditsOrRouteDecision) {
            val revision = `Merge outstanding feedback with the latest draft; solve only changed aspects outside the lock`(current)
            proposal = issue.withCurrentDraft { `Save revision and mark incorporated decisions together`(issue, revision) }
        }
        if (!proposal.readyForPlanning && !proposal.needsUser) {
            `Investigate and retain evidence gaps here`(issue)
            return syncBoardChanges(issue)
        }
        proposal = reviewDesign(issue, proposal) ?: return syncBoardChanges(issue)
        val askRoute = proposal.needsUser || (issue.phase == Phase.Discussion &&
            proposal.readyForPlanning && !issue.routeConfirmedByMandateOrReply(proposal))
        if (!askRoute) {
            if (proposal.readyForPlanning) issue.withCurrentDraft {
                `Verify reviewed route; enter or update Planning without changing the design`(issue, proposal)
            }
            if (!proposal.readyForPlanning || !issue.isFullyPlanned || issue.hasBlockers) {
                `Retain the technical gap and next step with the designer; execution dependencies only gate Active`(issue)
                return syncBoardChanges(issue)
            }
        }
        // Review is not authorization. Apply the board's grant to the whole current plan, not its file or line count.
        val direct = !askRoute && `Prove simple, safe and bloat-free under the explicit grant; no trade-off, frozen contract change or contrary instruction`(issue)
        if (!direct && (askRoute || !issue.hasExplicitApprovalFor(proposal))) {
            syncBoardChanges(issue)
            issue.withCurrentDraft { `Check the reviewed version and outstanding decision again before presenting`(issue, proposal) }
            `Resume the matching question or reply before asking once`(issue, proposal) {
                askUser(if (askRoute) `Recommend a route and ask only for the missing user decision`(proposal)
                        else `Discuss or approve this complete revision for Executable`(proposal))
            }
            continue // Reconcile the reply before deciding whether to revise, close or enqueue.
        }
        issue.withCurrentDraft {
            if (issue.phase != Phase.Planning || !issue.isFullyPlanned || issue.hasBlockers) return
            `Verify binding, review and current grant or explicit approval for this exact plan; stop on refusal, hold or superseding instructions`(issue, proposal)
            `Record authority source, revision and reason; never fabricate a reply`(issue)
            issue.moveTo(Phase.Executable)
        }
        if (!`Confirm authorized move by stable filename and receipt, including later phases`(issue)) return
        return archiveOwnReview(issue)
    } catch (_: ReviewOutdated) {
        // Keep the original reviewers. Reconcile feedback against the new version after unwinding the lock.
        continue
    }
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
