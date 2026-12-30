# Author and Review Skills

```kotlin
@file:Import("SKILL.md")
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

// Logical steps are not model turns. Optimize total cost to a correct result, not call count.
actual fun planToolCalls(model: Workflow, history: History) {
    val costs = reviewExecutionCost(history)
    // A separate role or session need not be a separate skill.
    `Record how callers reach each entry, including handoffs, schedules and recovery. Reuse an
        existing skill when it covers the intent. Add a SKILL.md only for independent discovery
        from natural language. For a step the caller already selects, point it to a function or
        plain .md under its owner. Load only the documents that function needs. Share the same
        operation across routes without changing who selects the target`(model, history)
    // Group related intents behind one entry. Allow multiple matches.
    // Keep meaningful filenames when moving guides inside a skill (e.g. better-mermaid-workflow.md, not mermaid.md).
    // Inventory caller operations before grouping. Keep a single implementation per operation.
    // Known callers may go straight to a guide. A model-only entry imports its declaration index lazily.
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

actual suspend fun authorSkill(userIntent: String): Path {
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
    val question = Question("Model and location for the skill:\n$model\n$location\nIs this right?")
    val confirmed = askUser(listOf(question))
    require(confirmed.accepted) // Do not write against an unconfirmed model or location.

    val skillPath = `Write the confirmed entry and any internal documents`(
        model, location, confirmed,
        rules = listOf(
            // name and description share the LLM's context budget. Write for selection, not execution.
            "choose a short, distinctive name; preserve established names",
            "describe each independent trigger in the user's words. Skip steps and what the name already says",
            "add aliases or boundaries only to prevent likely misses or false matches (e.g. isolated Sway GUI, not desktop control)",
            "body is AgentScript; comments inside code instead of prose outside",
            "use AgentScript expect/actual for every public operation, including same-file entries; keep helpers private or internal",
            "one function per case; no wrapper named after the skill; no types, parameters, or helpers the steps do not need",
            "principles and keywords for common sense; spell out only what agents get wrong",
            "merge and condense overlapping rules instead of appending per-incident clauses; never prescribe default-off write flags, rejection stopgaps, or ceremonial rituals as fixes",
            "constraints stay as narrow as the user stated them",
            "leave authorization to its owner. Do not add permission disclaimers or approval steps to capability guides",
            "mark behavior that has no past run as unverified",
            "never edit the user's own text unless asked",
        ),
    )
    reviewSkill(skillPath, cases = `Pick the user's past cases that have finished outputs`(history))
    return skillPath
}

actual suspend fun reviewSkill(skillPath: Path, cases: List<Case>) {
    do {
        // Example: devices explains how to connect, not whether an agent may read.
        `Treat wording that makes an agent skip or seek approval for already permitted work as a regression`(skillPath, cases)
        // Discovery only: test indirect wording, combined intents and near misses. Never execute these probes.
        `Give a fresh subagent only the requests and all available name/description pairs. Check for missed
            and extra matches. Trim redundant words, fix gaps and retest edits blind`(skillPath, cases)
        `Inventory public top-level declarations (functions and objects) in the entry and every owned guide,
            even files with no expect/actual markers. Exclude examples, data members, task scripts and
            private/internal helpers. Match each export both ways by implementation path and signature,
            including suspend, receiver, type parameters, name, ordered parameter names/types, varargs
            and result. Reject bare public declarations, missing, duplicate or stray pairs, and defaults
            on actual. Check defaults and call shapes against existing callers, including direct guides
            and model-only entries. Resolve imports from the shared installation as well as the checkout`(skillPath)
        val runs = cases.map { case ->
            // Fresh context per real case. No target hints or preloaded guides. Explicit paths bypass discovery.
            // Run safe parts for real; stub and record irreversible effects. Use historical results
            // for a desk check only when even the safe parts cannot run.
            val run = `Have a subagent replay the original request with the available skill names
                and descriptions, or follow the caller's explicit path`(case)
            `Check the selected file, function and target against the case. Check for missing prerequisites
                and unrelated documents`(run, skillPath, case)
            val output = `Compare the run with the user's finished output: content, selection, naming, location, side effects`(run, case.reference)
            val cost = reviewExecutionCost(`Pair the run's trace with the corresponding historical decisions`(run, case))
            output to cost
        }
        `Fix routing or output regressions and avoidable cost caused by the skill or missing guidance`(skillPath, runs)
        // Ablate only optional material. Keep the contract; recheck affected pairs after any edit.
        for (part in `Sections, comments and steps in the entry and its internal documents`(skillPath)) {
            if (`Results and execution cost stay as good without the part`(part)) `Remove the part, or condense it into a keyword`(part)
        }
        `Before retiring an entry, verify every affected caller against the replacement, including
            schedules and recovery even if absent from the cases. Keep unverified paths working`(skillPath, runs)
        val question = Question("Runs compared with your past outputs, plus unverified parts:\n$runs\nDoes the skill meet your requirements?")
        val feedback = askUser(listOf(question))
    } while (!feedback.accepted)
}
```
