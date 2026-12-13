---
name: agent-preference
description: Apply on task intake before deciding who executes, including planning, design, execution, user interaction, research, review and Kodex session creation.
---

# Agent Preference

```kotlin
// User choices override defaults. Resolve lazily for the target environment; never pin IDs.
// Match code4ai via `kodex provider list` or a confirmed current code4ai configuration.
// A denied lookup is not evidence of absence. Report unresolved settings; never guess IDs.
val astra = code4ai(model = "gpt-6.3-astra")
val sol = code4ai(model = "gpt-6.2-sol", reasoningEffort = "high")
// Online agy profile from `kodex acp client list`; repeat --acp-config for both keys.
val neon = acp("agy", "model=gemini-4-neon", "thought_level=xhigh")

// For optional planning, delegation, handoffs or review, compare against continuing locally:
// E[loss avoided + time saved] > E[extra inference + coordination + delay + false positives].
// Judge qualitatively; never invent scores or waive requested work.
fun handle(work: Work) {
    // The coordinator owns communication, integration and delivery. Assigned reviewers
    // investigate directly without routing their assignment back through this policy.
    if (work.isAssignedReviewPass) return executeLocally(work)
    // Choose for the current decision, not the whole project. No mandatory pipeline.
    if (work.isExplorationOrResearch || work.isReviewOrVerification)
        return crossCheck(work)

    val executor = when {
        work.isUserInteraction -> neon
        work.isWorkflowPlanning || work.isOpenEndedDesign -> astra
        // No material design decisions left; a written plan is neither necessary nor sufficient.
        work.isSufficientlyPlanned -> sol.orElse(neon)
        else -> neon
    }
    // Reuse a matching agent or `kodex agent spawn --name ... --stdin` with explicit runner.
    // No standalone CLI, native subagent tool or session fallback. Report spawn rejection.
    val result = when {
        currentAgent.matches(executor) || work.isTrivial -> executeLocally(work)
        else -> `Delegate by default and await the deliverable, not the receipt`(executor, work)
    }
    if (work.isOpenEndedDesign || `Extra review is worthwhile`(result))
        crossCheck(result)
}

fun crossCheck(subject: Subject) {
    // One owner per objective. Tell both participants to investigate directly, not re-delegate.
    // Never count the coordinator or author, even if the model matches. No forks.
    val pair = listOf(neon, sol).parallelMap { model ->
        `kodex agent spawn with fresh context and read-only reviewer assignment`(
            model, subject.requirements, subject.artifact, subject.primaryEvidence
        )
    }
    // No proposed verdict or peer findings before both first passes. Only these two
    // IDs may be reused across rounds. Missing seats are gaps, never filled locally.
    var known = subject.establishedFacts
    var round = `Obtain independent findings in parallel from shared inputs, not peer opinions`(pair, subject)
    while (true) {
        if (round.missingReviewer) return `Report partial evidence and missing review`(round)
        // Require evidence to dismiss a finding, including when the coordinator disagrees.
        val next = `Reconcile findings and counterexamples`(known, round)
        val delta = `Semantic changes excluding repetition and rewording`(known, next)
        known = next
        val affected = `Apply only authorized corrections once per scope; invalidate affected claims`(known)
        // Research: enough evidence for the decision. Verification: material claims supported.
        if (round.hasExchangedFindings && delta.isEmpty() && affected.isEmpty() &&
            subject.objectiveSatisfied(known)) return
        if (round.stalledOrCycling && !`Fresh evidence or method available`(subject))
            return `Report unresolved gaps, not success`(known)
        round = `Reuse both agents to challenge evidence, resolve disputes and recheck changes`(
            pair, delta, known.disputes, affected
        )
    }
}

/** Only on explicit request for an independent session. */
fun spawnSession(targetEnv: Environment = CurrentEnvironment) {
    val agyClientId = `Find online agy ACP profile ID for`(targetEnv, sh("kodex acp client list"))
    if (agyClientId != null) {
        `Run kodex session spawn`(
            acpClient = agyClientId,
            acpConfig = listOf("model=gemini-4-neon", "thought_level=high"),
        )
    } else {
        // unverified: no past run for environments without an agy profile
        `Run kodex session spawn`(targetEnv, sol)
    }
}
```
