---
name: agent-preference
description: Apply on task intake before deciding who executes, including planning, design, execution, user interaction, exploration, review and Kodex session creation.
---

# Agent Preference

```kotlin
// actual: SKILL.md
expect fun Work.isFixedDialogue(): Boolean
expect fun hasSmallScope(subject: Subject): Boolean
expect fun executionUnits(work: Work): List<Work>
expect fun executionRunner(work: Work): Agent?
expect fun handle(work: Work)
expect fun crossCheck(subject: Subject, prior: Review? = null): Review
expect fun spawnSession(targetEnv: Environment = CurrentEnvironment, work: Work? = null): Session

// The user's latest applicable runner and effort override defaults, including on refill or resume.
// Resolve lazily for the target environment; never pin IDs.
// Match LLM providers via `kodex llm list` (and `kodex llm models list <id>` to verify model/effort support) or a confirmed current configuration.
// A denied lookup is not evidence of absence. Report unresolved settings; never guess IDs.
// For new LLM agents and sessions pass --provider <id> --model <slug> and the requested --reasoning-effort.
// Try the same model's provider fallbacks in order before changing models, only on confirmed unavailability
// (e.g. unsupported model/effort, exhausted quota/balance, offline or persistent upstream error). Never silently lower effort.
// Reuse existing agents; reconcile uncertain launches instead of spawning a duplicate.
// Long-running orchestration, supervision and multi-step event-waiting loops require a runner confirmed
// to sustain multi-step tool loops and `await_event` without premature turn termination; if a runner
// repeatedly stops mid-workflow, fall back or surface the mismatch instead of retrying the same loop.
// Last Astra fallback: the tenant ProLite chatgpt_oauth provider supporting gpt-6.3-astra (resolved via `kodex llm list`).
val astra = responses("tokenflux-codex", model = "gpt-6.3-astra",
    fallbacks = listOf("memoh-floway", "code4ai", "chatgpt_oauth(ProLite)"))
// DeepSeek Flash Max: deepseek_responses only (skip title-gen providers and non-reasoning/128K proxies).
// Other models (e.g. Kimi, GLM, MiMo, MiniMax) stay explicit-request only.
val deepseek = responses("DeepSeek", model = "deepseek-flash", reasoningEffort = "max",
    fallbacks = listOf("tokenflux-deepseek"))
// Neon primary: tokenflux-gemini via Responses (codex_api), not Gemini Interactions.
// On fallback, resolve the target's online agy via `kodex acp client list` and pass --acp-client <id>
// with --acp-config model=<slug> --acp-config thought_level=<effort>. Default: xhigh.
private fun gemini(model: String, effort: String = "xhigh"): Agent =
    responses("tokenflux-gemini", model = model, reasoningEffort = effort,
        fallback = { acp("agy", "model=$model", "thought_level=$effort") })
val neon = gemini("gemini-4-neon")

// For optional planning, delegation or handoffs, compare against continuing locally:
// E[loss avoided + time saved] > E[extra inference + coordination + delay + false positives].
// Cost chooses among authorized methods only; never use it to obtain review or verification authority,
// invent scores or waive requested work.
// Classify the assigned role, not whether this particular turn needs a question.
actual fun Work.isFixedDialogue(): Boolean =
    `Own user dialogue in a fixed workflow: present settled material, ask prepared questions and relay replies.
        May dispatch owners and apply exact receipts, even when an existing grant skips the question.
        Every substantive decision and revision belongs to someone else`(this)

// Planning review depth only. Never use this test to choose an executor or grant review authority.
// Judge the whole task including subtasks and called skills, not the next edit or file count.
// Two views reusing one elapsed label can qualify; a one-file change to concurrent admission cannot.
actual fun hasSmallScope(subject: Subject): Boolean =
    `Require evidence for all four, without dropping or deferring any part of the goal:
        Context: the owning rule and its direct uses suffice. No open design question, material uncertainty or trade-off.
        Effects: one low-risk local change at one owner. Other edits only apply that rule or implement requested tests of it.
            No change to contracts, protocols, state, lifetimes or concurrency.
        Resources: no coordination across modules, other work or shared resources.
        Outcome: one concrete delivery condition covers the intended change and preserved behavior,
            independent of event order`(subject)

// Every executor, including a fallback, gets one bounded outcome with no design left to do.
private fun Work.isExecutionUnit(): Boolean =
    `One bounded outcome with known inputs, dependencies, allowed effects,
        steps, delivery condition and any assigned checks.
        The plan or direct instruction settles the implementation.
        Default lightweight unit tests and lightweight E2E/startup smoke are part of code delivery;
        heavy/high-side-effect isolation, real-device, live-service or production verification
        requires a verification plan settled through full Planning.
        No investigation, design or independent review remains`(this)

actual fun executionUnits(work: Work): List<Work> {
    if (work.isExecutionUnit()) return listOf(work)
    return `Split the remainder into small, independently deliverable outcomes, not files or tool calls.
        Keep dependencies, resources, authority, call identity, whole-task goal and any agreed acceptance.
        Splitting cannot supply missing authorization or a missing verification plan.
        Have Astra settle missing design; leave unresolved choices with the owner.
        Describe units only, never launch them here`(work, astra)
}

// Same order for implementation, repairs and scripted actions, regardless of duration.
actual fun executionRunner(work: Work): Agent? {
    if (!work.isExecutionUnit() || `An earlier attempt is live or its effects are unknown`(work)) return null
    val order = `Honor the latest explicit runner and effort; otherwise use this order`(work, listOf(neon, astra, deepseek))
    return order.firstOrNull { runner ->
        !`Confirmed unavailable or unable to finish this unit as specified`(runner, work)
    }
}

actual fun handle(work: Work) {
    // The assignment, not the model name, identifies an executor. Never re-route a fallback on arrival.
    if (work.isAssignedExecution) {
        if (!work.isExecutionUnit() || `An assigned check lacks its mandate`(work))
            return `Return the gap without acting`(work)

        return `Execute only the assigned unit. On drift, a missing decision
            or unplanned failure, return effects, evidence and remainder.
            Never redesign or re-delegate`(work)
    }
    // Neon hosts user interaction by default, including fixed dialogue. A child can only ask its parent.
    if (work.isFixedDialogue()) return `Run the fixed workflow in this root; do not spawn a dialogue relay`(work)
    // Complete only the pass covered by the original review assignment.
    if (work.isAssignedReviewPass) return executeLocally(work)
    // Route by the current deliverable. Research is a method, not a separate assignment.
    // "How does it work?" is exploration; "Which approach should we adopt?" is design.
    // Checking sources stays with the executor. Review evaluates an existing artifact or conclusion.
    if (work.isReview) {
        if (!`Human authorization covers this review`(work))
            return `Report the missing review mandate`(work)

        return `Use the assigned review method; preserve its owner.
            Use a single fresh-context read-only Astra seat for default pre-commit/pre-merge
            code diff review (never same-context self-review). Use crossCheck only for full
            plan review or an explicit dual-seat request`(work)
    }

    if (work.isVerification) {
        // Default lightweight unit tests and lightweight E2E/startup smoke for code changes are covered by the standing mandate.
        if (!`Standing lightweight-test mandate or explicit human authorization covers this verification`(work))
            return `Report the missing verification mandate`(work)

        if (`Heavy/high-side-effect isolation, real-device, live-service or production verification lacks a full Planning result`(work))
            return `Return the verification design gap to Planning`(work)

        if (!`The assigned verification steps are settled`(work))
            return `Return the missing decision to the owner`(work)
    }

    if (work.requiresUserInteraction) return `Keep the conversation in this root. Route the substantive
        assignments separately through handle; needing a user decision does not make the host the implementer`(work)
    // Use Kodex only: reuse the matching agent or kodex agent spawn with an explicit runner.
    val isPlanningOrDesign = work.isWorkflowPlanning || work.isOpenEndedDesign || work.isUncertainOrBoundaryOnly
    val isPureExploration = work.isExploration && !isPlanningOrDesign
    val specialist = if (isPlanningOrDesign || isPureExploration) {
        `Honor the latest explicit runner and effort; otherwise use Astra`(work, astra)
    } else null
    val execution = if (specialist == null) work else {
        val brief = `Isolate the investigation or design; exclude implementation`(work)
        val result = if (currentAgent.matches(specialist)) executeLocally(brief)
            else `Delegate and await the deliverable, not the receipt`(specialist, brief)
        val settled = when {
            `The workflow owns this plan review`(work) -> result
            `This assignment includes full plan review`(work) -> {
                val prior = `Recover the original seats and assignments`(work)
                val review = crossCheck(result, prior)
                `Use the settled plan or return its unresolved gap`(review) ?: return
            }
            else -> result
        }
        // A plan alone never authorizes implementation.
        `Extract only implementation requested and authorized by the original assignment, using the settled
            result. If none or unresolved, report the result or gap and return null`(work, settled) ?: return
    }
    `For each ready unit choose executionRunner. Reuse a matching executor; run locally only
        on a match. Mark it as assigned execution. Await results, not launch receipts. Reconcile uncertain
        effects before any retry. On confirmed runner failure reselect for the unfinished part only.
        Report blocked units. Return design gaps to Astra, re-split, then integrate returned deliverables
        against the original scope; reuse applicable results across stages. Before committing or merging
        code changes (excluding pure docs/board-only edits, unless explicitly skipped), run one
        fresh-context read-only Astra review on the final diff, resolve blocking defects or return
        design gaps to Astra, and recheck only the delta`(
        executionUnits(execution), ::executionRunner
    )
}

/**
 * Review the plan before implementation. Under-reviewed plans cause
 * rework and defensive patches. Challenge defects and needless complexity
 * while the design can still change.
 *
 * Subject carries the plan-review mandate or an explicit request for
 * dual-seat review of this target. Delivery is not a trigger for dual-seat
 * crossCheck (default pre-commit/pre-merge code review uses single-seat Astra).
 */
actual fun crossCheck(subject: Subject, prior: Review?): Review {
    if (!`The subject carries an applicable plan-review or dual-seat mandate`(subject))
        return `Return incomplete Review with the authorization gap`(subject)
    // One owner per objective. Tell both participants to investigate directly, not re-delegate.
    // Never count the coordinator or author, even if the model matches. No forks.
    // Audit both defects/gaps and optimality/ablation: challenge redundant layers and defensive bloat instead of only stacking patches.
    // Recover by objective and seat, not by the currently available runner. An unknown creation is not an empty seat.
    val pair = listOf(neon, astra).parallelMap { model ->
        `Reconcile original child ID, assignment and result; spawn only if confirmed never created`(prior, model) {
            `kodex agent spawn with fresh context and read-only reviewer assignment`(
                model, subject.requirements, subject.artifact, subject.primaryEvidence
            )
        }.also { `Retain each ID and assignment receipt immediately in the owner's history`(it) }
    }
    // No proposed verdict or peer findings before both first passes. Only these two
    // IDs may be reused across rounds. Missing seats are gaps, never filled locally.
    var current = subject
    var known = prior?.stillValidFacts(subject) ?: subject.establishedFacts
    // Keep partial findings private. Finish both independent passes on the same inputs before sharing findings.
    // On revision use the same pair for affected claims and open disputes; never reissue accepted work.
    // Finish other assigned work before waiting; do not start a third review. Use the caller's event-wait tool, not status
    // or task polling. New spawns return fresh `completion_event_id`s. Follow-up `submit` returns only acceptance:
    // the same `completion_event_id` can still expose an earlier completion (including `compact --resume false`)
    // until the new turn starts (`turn_clock` advances), and `stopped:<turn>` signals only a turn stop (e.g. a
    // parked wait), not review completion. On new mail, disconnect, or timeout, reconcile remaining seats without
    // respawning and resume waiting only for unfinished IDs. Read and judge each result against this assignment.
    // Compact a high-context reviewer with --resume false only when needed
    // before a follow-up submit. Its stop is not the new review's completion.
    var round = `Collect or resume the matching round, reconciling receipts before submit`(pair, subject, prior)
    while (true) {
        if (round.missingReviewer) return `Report and return incomplete review with receipts and missing seat`(current, pair, round, known)
        // Include one-sided and shared findings; silence, consensus and coordinator dissent prove nothing.
        // Accept or dismiss only after peer challenge and verified primary evidence establishing or refuting
        // the claim and its impact (e.g. actual entry points/guards for code defects; equivalence/unreachability for ablation).
        val checked = `Review findings for false positives against primary evidence`(round, known)
        // Keep new, materially changed, unchallenged, or inconclusive claims/rebuttals in known.disputes;
        // drop disproved false positives. Only confirmed findings may drive corrections or be reported as facts.
        val next = `Reconcile checked defects, counterexamples, and ablation opportunities`(known, checked)
        val delta = `Semantic changes excluding repetition and rewording`(known, next)
        known = next
        val (revised, affected) = `Apply only confirmed authorized corrections to a revisable plan once per scope;
            keep read-only targets unchanged and retain confirmed findings;
            invalidate affected claims and return the resulting subject and affected scope`(current, known)
        current = revised
        // Plan: confirmed defects and unnecessary complexity are resolved
        // in the revised plan.
        // Read-only review: material claims and ablation findings are settled
        // against primary evidence without changing the target.
        if (affected.isEmpty() && known.disputes.isEmpty() && current.objectiveSatisfied(known))
            return `Return the settled final artifact and premises with both IDs, matching receipts and resolved findings`(current, pair, known, round)
        // Bound follow-ups to the finite review scope: select only unchallenged claims/rebuttals, affected scopes,
        // or untried decisive evidence paths (consume once; exclude stalled, cycling, or restated work).
        val pending = `Select remaining cross-checks, affected scopes, and untried decisive evidence paths`(known, delta, affected, round)
        if (pending.isEmpty()) return `Report and return incomplete review with receipts and unresolved gaps`(current, pair, round, known)
        round = `Reuse both agents to challenge claims and rebuttals, pursue untried evidence, and recheck changes`(
            pair, current, pending
        )
    }
}

/** Only on explicit request for an independent session. Explicit runner requirements take precedence. */
actual fun spawnSession(targetEnv: Environment, work: Work?): Session {
    // Reuse a choice already resolved by the caller (e.g. before reserving an intent); otherwise
    // honor the caller's explicit runner and effort or default to neon with reasoningEffort = "high".
    // Resolve providers dynamically via the provider rules above (fallback only if primary is confirmed
    // unavailable). Never guess IDs or switch providers after an uncertain outcome.
    val choice = `Reuse caller-resolved choice; otherwise honor explicit runner and effort or resolve
        neon with reasoningEffort = "high" for targetEnv via the provider rules above`(targetEnv, neon.withReasoningEffort("high"), work)
        ?: error("Runner unresolved: report the gap and preserve any handoff or reservation for recovery")
    // Run kodex session spawn once for an independent root with --cwd, the resolved runner flags,
    // plus optional --name and first --message.
    // Consume the original creation receipt and, when requested, the unique
    // first-delivery receipt. Match root, workspace, model and author once.
    // On missing or uncertain results preserve the intent and IDs for recovery.
    // Never retry, resend or switch providers.
    return `Spawn once and return the matching independent Session`(
        targetEnv, choice, work
    )
}
```
