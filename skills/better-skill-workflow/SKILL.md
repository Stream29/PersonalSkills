---
name: better-skill-workflow
description: Use when authoring or reviewing agent skills to ensure they are properly modeled, code-first, and verified against real user scenarios.
---

# Better Skill Workflow

```kotlin
@file:Import("../../harness/agent-script/SKILL.md")
@file:Import("../../harness/ask-user/SKILL.md")

// Start from the work owed, even when there was no spawn, read or complaint.
fun reviewExecutionCost(history: History): List<Finding> {
    val decisions = `Trace each requirement to the responsible agent, options and inputs available
        at decision time, then to the result, its use and any rework`(history)
    // Respect user choices, roles, required independent review and actual runner availability.
    `Compare local work, resuming the owner and a scoped subagent under the applicable agent-preference.
        Look for missed delegation (e.g. bulk investigation crowding out the parent) and needless
        delegation (e.g. a relay or duplicate with no independent value)`(decisions)
    // Check what this agent saw, not what another agent read. Account for injection, handoffs,
    // changed revisions and compaction. No read event or citation alone proves nothing.
    `Match required facts and rules to the context actually delivered before each decision.
        Identify redundant loads and missing prerequisites; distinguish visible but ignored guidance`(decisions)
    `Check split calls, repeated reads, oversized returns and avoidable scripts`(decisions)
    // Count parent and child inputs, outputs, coordination and repairs. Use measured usage when
    // available; otherwise cite concrete work added or avoided, not invented token savings.
    return `Show the consequence and a lower-cost path to a correct result preserving permissions,
        independence, useful parallelism, outputs, errors and recovery, or mark unverified`(decisions)
}

// Logical steps are not model turns. Optimize total cost to a correct result, not call count.
fun planToolCalls(model: Workflow, history: History) {
    val costs = reviewExecutionCost(history)
    // A separate role or session need not be a separate skill.
    `Record how callers reach each entry, including handoffs, schedules and recovery. Reuse an
        existing skill when it covers the intent. Add a SKILL.md only for independent discovery
        from natural language. For a step the caller already selects, point it to a function or
        plain .md under its owner. Load only the documents that function needs. Share the same
        operation across routes without changing who selects the target`(model, history)
    `Specify only non-obvious delegation boundaries, required inputs and what each handoff must return`(model, costs)
    // For investigation, teach data relationships, evidence and pitfalls. Let the agent compose
    // queries for the case. Bundle code only if actual runs show a stable operation whose
    // reliability or cost benefit outweighs maintaining it.
    `Choose existing tools and dynamic queries first; justify any dedicated script from real runs`(model, history)
    // Trace actual calls to the next decision. Data dependencies alone need no model turn:
    // e.g. fetch, filter and group in one terminal; return evidence and errors, not raw rows.
    `Batch known work in one call where reliable; reuse results and pipe deterministic branches locally`(model, history)
    `Keep boundaries for judgment, approval, external waits, tool limits and safe recovery`(model)
}

fun authorSkill(userIntent: String): Path {
    // Ground the skill in what the user actually did, not in what the workflow could be.
    // Look in ~/.gemini/antigravity*/brain/*/.system_generated/logs, ~/.codex/sessions, and kanban/done.
    val history = `Collect the user's real runs of this workflow: conversations, task scripts, finished outputs, corrections`(userIntent)
    val existing = `Find the existing skill to upgrade and the neighboring skills whose style to follow`(userIntent)
    if (existing != null) {
        // Rewrites must not regress: keep everything the current skill already does well.
        `List what the existing skill does well and which user corrections it encodes`(existing)
    }

    val model = `Model the workflow from history`(
        history,
        aspects = listOf(
            "steps, decisions, loops, and suspension points",
            "inputs and how to select them: criteria plus the user's positive and negative examples",
            "outputs: location, naming from stable source facts (e.g. publish date, not run date or batch index), state such as unread/archived",
            "side effects on sources and the outside world, e.g. remove the processed item from the queue",
            "re-runs: items already processed, partial failures",
        ),
    )
    planToolCalls(model, history)
    val location = `Choose project, shared or local ownership and the entry paths. Keep internal steps
        with the owning workflow, including existing project documents`(model, userIntent, existing)
    // Explain the background in the message before asking.
    val confirmed = askUser("Model and location for the skill:\n$model\n$location\nIs this right?")

    val skillPath = `Write the confirmed entry and any internal documents`(
        model, location, confirmed,
        rules = listOf(
            "body is AgentScript; comments inside code instead of prose outside",
            "one function per case; no wrapper named after the skill; no types, parameters, or helpers the steps do not need",
            "principles and keywords for common sense; spell out only what agents get wrong",
            "constraints stay as narrow as the user stated them",
            "mark behavior that has no past run as unverified",
            "never edit the user's own text unless asked",
        ),
    )
    reviewSkill(skillPath, cases = `Pick the user's past cases that have finished outputs`(history))
    return skillPath
}

fun reviewSkill(skillPath: Path, cases: List<Case>) {
    do {
        val runs = cases.map { case ->
            // Start from the real caller in fresh context. Preloading the target hides routing failures.
            // Run safe parts for real; stub and record irreversible effects. Use historical results
            // for a desk check only when even the safe parts cannot run.
            val run = `Have a subagent replay the original request with the available skill descriptions
                and no hint about the target, or follow the caller's explicit path`(case)
            `Check the selected file, function and target against the case. Check for missing prerequisites
                and unrelated documents`(run, skillPath, case)
            val output = `Compare the run with the user's finished output: content, selection, naming, location, side effects`(run, case.reference)
            val cost = reviewExecutionCost(`Pair the run's trace with the corresponding historical decisions`(run, case))
            output to cost
        }
        `Fix routing or output regressions and avoidable cost caused by the skill or missing guidance`(skillPath, runs)
        // Ablate before asking: drop or condense each part; keep it only if runs get worse without it.
        for (part in `Sections, comments and steps in the entry and its internal documents`(skillPath)) {
            if (`Results and execution cost stay as good without the part`(part)) `Remove the part, or condense it into a keyword`(part)
        }
        `Before retiring an entry, verify every affected caller against the replacement, including
            schedules and recovery even if absent from the cases. Keep unverified paths working`(skillPath, runs)
        val feedback = askUser("Runs compared with your past outputs, plus unverified parts:\n$runs\nDoes the skill meet your requirements?")
    } while (!feedback.accepted)
}
```
