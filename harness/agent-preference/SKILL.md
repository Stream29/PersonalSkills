---
name: agent-preference
description: Apply on task intake before deciding who executes, including planning, design, execution, user interaction, exploration, review and Kodex session creation.
---

# Agent Preference

```kotlin
// actual: SKILL.md
expect fun Work.isFixedDialogue(): Boolean
expect fun handle(work: Work)
expect fun crossCheck(subject: Subject, prior: Review? = null): Review
expect fun spawnSession(targetEnv: Environment = CurrentEnvironment, work: Work? = null): Session

// User choices override defaults. Resolve lazily for the target environment; never pin IDs.
// Match Responses providers via `kodex provider list` or a confirmed current configuration.
// A denied lookup is not evidence of absence. Report unresolved settings; never guess IDs.
// New Astra agents and sessions: pass --provider <id> --model <slug> explicitly, preserving requested effort.
// Use the fallback only when the primary is confirmed unavailable (e.g. absent, unsupported model, quota exhausted or outage).
// Reuse existing agents; reconcile uncertain launches instead of spawning a duplicate.
val astra = responses("tokenflux-codex", model = "gpt-6.3-astra", fallbackProvider = "code4ai")
// DeepSeek Flash Max: DeepSeek (deepseek_responses), --provider <id> --model deepseek-flash --reasoning-effort max.
val deepseek = responses("DeepSeek", model = "deepseek-flash", reasoningEffort = "max")
// Online agy profile from `kodex acp client list`; repeat --acp-config for both keys.
val neon = acp("agy", "model=gemini-4-neon", "thought_level=xhigh")
val helium = acp("agy", "model=gemini-helium", "thought_level=xhigh")

// Guiding principle:
// - Prefer Neon (agy) for user interaction, including fixed user dialogue.
//   Use DeepSeek Flash Max ONLY as Neon's fallback for fixed user dialogue when agy/Neon is confirmed unavailable.
// - Prefer Helium (fast and cheap) for pure execution as an AgentScript interpreter:
//   the plan fixes the steps, branches and completion checks. No design or review remains.
// - Prefer Neon for other high-volume, closed-boundary, well-specified work
//   that can be specified constructively (stating what it is / what to do).
// - Prefer Astra (specify/reduce into constructive tasks, or execute directly) for uncertain,
//   open-world work that may need mid-flight redesign and can only be specified by boundaries.
// For optional planning, delegation, handoffs or review, compare against continuing locally:
// E[loss avoided + time saved] > E[extra inference + coordination + delay + false positives].
// Judge qualitatively; never invent scores or waive requested work.
// Classify the assigned role, not whether this particular turn needs a question.
actual fun Work.isFixedDialogue(): Boolean =
    `Own user dialogue in a fixed workflow: present verified material, ask prepared questions and relay replies.
        May dispatch owners and apply exact receipts, even when an existing grant skips the question.
        Every substantive decision and revision belongs to someone else`(this)

actual fun handle(work: Work) {
    // Choose the dialogue runner at root creation. A child can only ask its parent.
    if (work.isFixedDialogue()) return `Run the fixed workflow in this root; do not spawn a dialogue relay`(work)
    if (currentAgent.matches(deepseek)) {
        // Before all local shortcuts, including trivial execution and review.
        return `Resume the owner or delegate via Kodex: Astra for design, trade-offs and revisions;
            Neon for investigation and verification. The owner handles execution and any required
            independent crossCheck. Await a user-ready answer or question`(work, astra, neon)
    }
    // The coordinator owns communication, integration and delivery. Assigned reviewers
    // investigate directly without routing their assignment back through this policy.
    if (work.isAssignedReviewPass) return executeLocally(work)
    // Route by the current deliverable. Research is a method, not a separate assignment.
    // "How does it work?" is exploration; "Which approach should we adopt?" is design.
    // Checking sources stays with the executor. Review evaluates an existing artifact or conclusion.
    if (work.isReviewOrVerification) {
        crossCheck(work)
        return
    }

    val executor = when {
        work.requiresUserInteraction -> neon // mixed interaction and substantive work
        work.isExploration -> neon
        work.isWorkflowPlanning || work.isOpenEndedDesign || work.isUncertainOrBoundaryOnly -> astra
        // Judge the actual steps, including called skills, not the presence of a script.
        // At an unscripted decision, Helium returns progress and results to the coordinator
        // to route only the remaining work through handle.
        work.isPlanExecution && work.isPureExecution -> helium
        work.isPlanExecution -> {
            // Neon must receive a sufficiently decomposed task: clear scope, dependencies
            // and completion criteria, with no material design decisions left.
            // Astra atomically judges sufficiency and decomposes if needed
            // (locally only when already Astra; otherwise delegate to Astra via Kodex below).
            if (work.isClearedByAstra) neon
            else when (val decision = `Have Astra judge sufficiency and decompose if needed`(work)) {
                KeepAsIs -> neon
                is Decomposed -> return `Route each resulting task through handle`(decision.tasks) // Astra-ready execution tasks are cleared
            }
        }
        else -> neon // constructive closed-boundary work
    }
    // Reuse a matching agent or `kodex agent spawn --name ... --message ...` with explicit runner.
    // No standalone CLI, native subagent tool or session fallback. Report spawn rejection.
    val result = when {
        currentAgent.matches(executor) -> executeLocally(work)
        work.isTrivial && !work.isExploration && !work.requiresUserInteraction -> executeLocally(work)
        else -> `Delegate by default and await the deliverable, not the receipt`(executor, work)
    }
    val needsReview = if (work.isExploration) {
        `User requested independent review of the findings`(work) ||
            `Independent review could resolve a remaining dispute that changes the conclusion`(result)
    } else {
        work.isOpenEndedDesign || `Extra review is worthwhile`(result)
    }
    if (needsReview) crossCheck(result)
}

actual fun crossCheck(subject: Subject, prior: Review?): Review {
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
        val (revised, affected) = `Apply only confirmed authorized corrections once per scope;
            invalidate affected claims and return the resulting subject and affected scope`(current, known)
        current = revised
        // Exploration: resolve the dispute or meet the requested review. Verification: support material claims.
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
    val agyClientId = `Find online agy ACP profile ID for`(targetEnv, sh("kodex acp client list"))
    if (agyClientId != null && `agy Neon is available (not confirmed quota-exhausted or out)`(agyClientId)) {
        return `Run kodex session spawn once with the workspace in --cwd, the ACP flags and any first --message;
            retain both creation and submission receipts`(
            targetEnv,
            acpClient = agyClientId,
            acpConfig = listOf("model=gemini-4-neon", "thought_level=high"),
            work = work,
        )
    }
    if (work?.isFixedDialogue() == true) {
        // Fallback for fixed dialogue only when agy/Neon is confirmed unavailable.
        // Missing or ambiguous DeepSeek provider: report the gap, never guess IDs or silently inherit.
        return `Run kodex session spawn once with the resolved Responses flags, the workspace in --cwd
            and the complete first --message. Retain both creation and submission receipts`(targetEnv, deepseek, work)
    }
    // unverified: no past run for environments without an agy profile
    return `Run kodex session spawn`(targetEnv, astra)
}
```
