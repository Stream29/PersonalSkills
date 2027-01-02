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
expect fun spawnSession(targetEnv: Environment = CurrentEnvironment, work: Work? = null): Session

// actual: cross-check.md
expect fun crossCheck(subject: Subject, prior: Review? = null): Review

// Latest user runner/effort wins, including refill and resume. Never silently lower effort.
// Resolve on demand at destination: `kodex llm list`, `kodex llm models list <id>` or verified config.
// Never pin or guess IDs. Report unknowns; denied lookup isn't absence.
// New LLM agents/sessions: --provider <id> --model <slug> --reasoning-effort <effort>.
// Fall back only if unsupported, out of quota/balance, offline or persistently failing.
// Exhaust providers in order before changing models. Reconcile uncertain launches; never duplicate.
// For long orchestration and supervision require reliable tool loops and `await_event`.
// On repeated early stops fall back or report the mismatch.
val astra = responses("tokenflux-codex", model = "gpt-6.3-astra",
    fallbacks = listOf("memoh-floway", "code4ai", "chatgpt_oauth(ProLite)")) // tenant ProLite OAuth
// DeepSeek Flash Max: deepseek_responses only (skip title-gen and non-reasoning/128K proxies).
val deepseek = responses("DeepSeek", model = "deepseek-flash", reasoningEffort = "max",
    fallbacks = listOf("tokenflux-deepseek"))
// Neon: tokenflux-gemini via Responses (codex_api), not Gemini Interactions.
// Fallback: target's online agy (`kodex acp client list`), --acp-client <id>, --acp-config per key.
private fun gemini(model: String, effort: String = "xhigh"): Agent =
    responses("tokenflux-gemini", model = model, reasoningEffort = effort,
        fallback = { acp("agy", "model=$model", "thought_level=$effort") })
val neon = gemini("gemini-4-neon")
// Models outside these defaults require an explicit request.

// Optional planning/handoff vs local: expected loss avoided + time saved must outweigh
// inference, coordination, delay and false positives. No invented scores, new grants or waivers.
actual fun Work.isFixedDialogue(): Boolean =
    `Role (not turn): present settled material, ask prepared questions, relay replies.
        May dispatch owners and apply exact receipts even on preapproval.
        Others own all decisions and revisions`(this)

// Review depth only, not authority or runner choice. Judge the whole task including subtasks
// and skills: a shared label in two views may qualify; concurrency in a single file does not.
actual fun hasSmallScope(subject: Subject): Boolean =
    `Evidence for all four without dropping or deferring any goal:
        Context: owning rule and direct uses suffice; no open design question, material uncertainty or trade-off.
        Effects: one low-risk local edit at one owner (others only apply it or add requested tests);
            no contract, protocol, state, lifetime or concurrency change.
        Resources: no cross-module, cross-work or shared-resource coordination.
        Outcome: one concrete order-independent delivery condition for change and preserved behavior`(subject)

private fun Work.isExecutionUnit(): Boolean =
    `One outcome settled by plan or instruction: inputs, dependencies, allowed effects,
        steps, delivery condition and mandated checks per AGENTS.md. No investigation,
        design or independent review left to the executor or fallback`(this)

actual fun executionUnits(work: Work): List<Work> {
    if (work.isExecutionUnit()) return listOf(work)
    return `Describe, never launch, small deliverables (not files/calls). Preserve goal,
        dependencies, resources, grants, call identity and acceptance. Splitting cannot grant
        authority or settle missing verification. Astra resolves design; owner decides`(work, astra)
}

// Same order for implementation, repairs and scripted actions, regardless of duration.
actual fun executionRunner(work: Work): Agent? {
    if (!work.isExecutionUnit() || `Earlier attempt is live or effects are unknown`(work)) return null
    return `Explicit runner/effort else`(work, listOf(neon, astra, deepseek))
        .firstOrNull { !`Confirmed unavailable or unable to finish unit as specified`(it, work) }
}

actual fun handle(work: Work) {
    // Assignment (not model) identifies an executor; never re-route a fallback on arrival.
    if (work.isAssignedExecution) {
        if (!work.isExecutionUnit() || `Assigned check lacks mandate`(work))
            return `Return gap without acting`(work)
        return `Execute only assigned unit; on drift, missing decision or unplanned failure
            return effects, evidence and remainder; never redesign or re-delegate`(work)
    }
    // Neon hosts user dialogue by default (children can only ask their parent).
    if (work.isFixedDialogue()) return `Run fixed workflow in this root; never spawn a dialogue relay`(work)
    if (work.isAssignedReviewPass) return executeLocally(work) // originally assigned pass only
    // Route by deliverable, not research steps. Review judges an artifact or conclusion;
    // checking sources stays with the executor.
    if (work.isReview) {
        if (!`Covered by AGENTS.md review mandate or explicit human grant`(work))
            return `Report missing review mandate`(work)
        return `Keep owner and method. Final code diff: one fresh read-only Astra, never
            self-review. Use crossCheck only for full plan or explicit dual review`(work)
    }
    if (work.isVerification) {
        if (!`Covered by AGENTS.md test mandate or explicit human grant`(work))
            return `Report missing verification mandate`(work)
        if (`Heavy/high-side-effect, real-device, live-service or production check lacks full Planning`(work))
            return `Return verification design gap to Planning`(work)
        if (!`Assigned verification steps are settled`(work))
            return `Return missing decision to owner`(work)
    }
    if (work.requiresUserInteraction)
        return `Keep dialogue in this root; route substantive work via handle (asking does not make host implementer)`(work)
    // Kodex only: reuse matching agent or `kodex agent spawn` with explicit runner.
    val execution = if (work.isWorkflowPlanning || work.isOpenEndedDesign ||
        work.isUncertainOrBoundaryOnly || work.isExploration) {
        val specialist = `Explicit runner/effort else Astra`(work, astra)
        val brief = `Investigation or design only`(work)
        val result = if (currentAgent.matches(specialist)) executeLocally(brief)
            else `Delegate and await deliverable, not receipt`(specialist, brief)
        val settled = if (`Full review assigned and not owned by workflow`(work)) {
            `Use settled plan or report gap`(crossCheck(result, `Recover seats and assignments`(work))) ?: return
        } else result
        `Extract only implementation originally requested and authorized. If none or
            unresolved, report the result or gap and return null`(work, settled) ?: return
    } else work
    `Per ready unit use executionRunner; reuse a match (local only on match). Mark assigned
        execution; await deliverables, not receipts. Reconcile unknowns before retry. Reselect
        only unfinished work after confirmed runner failure. Report blocks. Return design gaps
        to Astra and re-split. Integrate to original scope, reusing results. Apply AGENTS.md
        before commit/merge; fix blockers or return design gaps; recheck only changes`(
        executionUnits(execution), ::executionRunner)
}

/** Explicit request for an independent session only; explicit runner requirements win. */
actual fun spawnSession(targetEnv: Environment, work: Work?): Session {
    val choice = `Reuse caller-resolved choice; else explicit runner/effort or resolve default via provider rules`(
        targetEnv, neon.withReasoningEffort("high"), work
    ) ?: error("Runner unresolved: report gap and preserve handoff/reservation for recovery")
    // Run `kodex session spawn` once (--cwd, resolved flags, optional --name / first --message).
    // Consume creation and (if requested) unique first-delivery receipts, matching root, workspace, model
    // and author once. On missing/uncertain outcome keep intent/IDs; never retry, resend or switch providers.
    return `Spawn once and return matching Session`(targetEnv, choice, work)
}
```
